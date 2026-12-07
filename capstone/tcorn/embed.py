"""Fetch TESSERA embeddings for point tables, in resumable chunks."""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from geotessera import GeoTesseraZarr

EMB_COLS = [f"e{i:03d}" for i in range(128)]


def sample(points: gpd.GeoDataFrame, year: int, out_parquet: str,
           chunk: int = 2000, gt: GeoTesseraZarr | None = None) -> pd.DataFrame:
    """Add 128 embedding columns to every point and save to parquet.

    Chunks already on disk are skipped, so an interrupted run resumes.
    Rows without an embedding (water, gaps) come back as NaN.
    """
    gt = gt or GeoTesseraZarr()
    out = Path(out_parquet)
    parts_dir = out.with_suffix(".parts")
    parts_dir.mkdir(parents=True, exist_ok=True)
    pts = points.to_crs(4326)
    for start in range(0, len(pts), chunk):
        part = parts_dir / f"{start:08d}.parquet"
        if part.exists():
            continue
        sub = pts.iloc[start:start + chunk]
        coords = [(g.x, g.y) for g in sub.geometry]
        X = gt.sample_points(coords, year=year)
        df = pd.DataFrame(X, columns=EMB_COLS, index=sub.index)
        df.insert(0, "lat", [c[1] for c in coords])
        df.insert(0, "lon", [c[0] for c in coords])
        pd.concat([sub.drop(columns="geometry"), df], axis=1).to_parquet(part)
    full = pd.concat([pd.read_parquet(p) for p in sorted(parts_dir.glob("*.parquet"))])
    full.to_parquet(out)
    return full


def matrix(df: pd.DataFrame) -> np.ndarray:
    return df[EMB_COLS].to_numpy(np.float32)
