"""Area of interest: state boundary, processing tiles and random points."""
import math
import geopandas as gpd
import numpy as np
from shapely.geometry import box, Point


def load_boundary(path: str) -> gpd.GeoDataFrame:
    """Read the state polygon and return it dissolved, in EPSG:4326."""
    gdf = gpd.read_file(path).to_crs(4326)
    return gpd.GeoDataFrame(geometry=[gdf.union_all()], crs=4326)


def make_tiles(boundary: gpd.GeoDataFrame, tile_deg: float = 0.1) -> gpd.GeoDataFrame:
    """Grid of tile_deg boxes aligned to multiples of tile_deg, kept if they touch the boundary."""
    geom = boundary.geometry.iloc[0]
    w, s, e, n = geom.bounds
    w, s = math.floor(w / tile_deg) * tile_deg, math.floor(s / tile_deg) * tile_deg
    rows = []
    for x in np.arange(w, e, tile_deg):
        for y in np.arange(s, n, tile_deg):
            b = box(round(x, 6), round(y, 6), round(x + tile_deg, 6), round(y + tile_deg, 6))
            if b.intersects(geom):
                rows.append({"tile_id": f"{x:+08.2f}_{y:+07.2f}", "geometry": b})
    tiles = gpd.GeoDataFrame(rows, crs=4326)
    # UTM zone of the tile centre (TESSERA stores each zone on its own grid)
    tiles["utm_zone"] = ((tiles.geometry.centroid.x + 180) // 6 + 1).astype(int)
    tiles["inside_frac"] = tiles.geometry.intersection(geom).area / tiles.geometry.area
    return tiles


def random_points(boundary: gpd.GeoDataFrame, n: int, seed: int = 0) -> gpd.GeoDataFrame:
    """Simple random sample of n points inside the boundary (rejection sampling)."""
    geom = boundary.geometry.iloc[0]
    rng = np.random.default_rng(seed)
    w, s, e, nn = geom.bounds
    pts = []
    from shapely import prepared
    pg = prepared.prep(geom)
    while len(pts) < n:
        xs = rng.uniform(w, e, n * 2)
        ys = rng.uniform(s, nn, n * 2)
        pts += [Point(x, y) for x, y in zip(xs, ys) if pg.contains(Point(x, y))]
    gdf = gpd.GeoDataFrame(geometry=pts[:n], crs=4326)
    gdf["point_id"] = np.arange(n)
    return gdf
