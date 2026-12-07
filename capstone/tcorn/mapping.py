"""Wall-to-wall map: stream TESSERA tile by tile, classify, write small GeoTIFFs."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import joblib
import numpy as np
import rasterio
from rasterio.features import geometry_mask
import geopandas as gpd
from shapely.geometry import box

_GT = None  # one GeoTesseraZarr per worker process


def _gt():
    global _GT
    if _GT is None:
        from geotessera import GeoTesseraZarr
        _GT = GeoTesseraZarr()
    return _GT


def classify_tile(tile_bounds, year, model_path, boundary_wkt, out_path, target_class=1, rows=256):
    """Classify one tile. Writes band 1 = class (0 = nodata), band 2 = P(target) x 250."""
    from geotessera.store import TesseraAccessor
    from shapely import wkt
    out_path = Path(out_path)
    if out_path.exists():
        return str(out_path), "skipped"
    model = joblib.load(model_path)
    emb, scales, transform, crs = _gt().read_region_quantized(tile_bounds, year)
    H, W, _ = emb.shape
    # Keep only pixels whose centre is inside (tile box AND state). Each pixel then belongs to exactly one tile.
    area = gpd.GeoSeries([box(*tile_bounds).intersection(wkt.loads(boundary_wkt))], crs=4326).to_crs(crs)
    keep = geometry_mask(area, out_shape=(H, W), transform=transform, invert=True)
    cls = np.zeros((H, W), np.uint8)
    prob = np.zeros((H, W), np.uint8)
    t_idx = list(model.classes_).index(target_class) if target_class in model.classes_ else None
    for r0 in range(0, H, rows):
        block = TesseraAccessor.dequantise(emb[r0:r0 + rows].transpose(2, 0, 1), scales[r0:r0 + rows])
        flat = block.reshape(-1, block.shape[-1])
        ok = np.isfinite(flat).all(1) & keep[r0:r0 + rows].ravel()
        if not ok.any():
            continue
        p = model.predict_proba(flat[ok])
        c = np.zeros(flat.shape[0], np.uint8)
        c[ok] = model.classes_[p.argmax(1)]
        cls[r0:r0 + rows] = c.reshape(block.shape[:2])
        if t_idx is not None:
            q = np.zeros(flat.shape[0], np.uint8)
            q[ok] = np.round(p[:, t_idx] * 250).astype(np.uint8)
            prob[r0:r0 + rows] = q.reshape(block.shape[:2])
    tmp = out_path.with_suffix(".tmp.tif")
    with rasterio.open(tmp, "w", driver="GTiff", height=H, width=W, count=2, dtype="uint8",
                       crs=crs, transform=transform, nodata=0, compress="deflate", tiled=True) as dst:
        dst.write(cls, 1)
        dst.write(prob, 2)
    tmp.rename(out_path)  # only finished tiles get the final name, so reruns resume safely
    return str(out_path), "done"


def run(tiles: gpd.GeoDataFrame, boundary: gpd.GeoDataFrame, year: int, model_path: str,
        out_dir: str, target_class: int = 1, n_workers: int = 4):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bwkt = boundary.geometry.iloc[0].wkt
    jobs = []
    with ProcessPoolExecutor(n_workers) as ex:
        for t in tiles.itertuples():
            zdir = out_dir / f"utm{t.utm_zone}"
            zdir.mkdir(exist_ok=True)
            jobs.append(ex.submit(classify_tile, t.geometry.bounds, year, model_path, bwkt,
                                  zdir / f"{t.tile_id}.tif", target_class))
        for i, f in enumerate(as_completed(jobs), 1):
            try:
                path, status = f.result()
            except Exception as e:  # keep going; failed tiles are simply rerun next time
                print("FAILED", e)
                continue
            if i % 50 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)} tiles", flush=True)
