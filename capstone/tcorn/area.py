"""Area from a map (pixel counting) and bias-corrected area with confidence intervals."""
from pathlib import Path
import numpy as np
import pandas as pd
import rasterio


def count_pixels(map_dir: str) -> pd.DataFrame:
    """Pixel count and area (ha) per class over all tile GeoTIFFs. A 10 m UTM pixel = 0.01 ha."""
    counts = {}
    for f in Path(map_dir).rglob("*.tif"):
        if f.name.endswith(".tmp.tif"):
            continue
        with rasterio.open(f) as src:
            a = src.read(1)
            px_ha = abs(src.transform.a * src.transform.e) / 10_000
        vals, n = np.unique(a[a > 0], return_counts=True)
        for v, k in zip(vals, n):
            counts[int(v)] = counts.get(int(v), 0) + int(k) * px_ha
    df = pd.DataFrame({"class": list(counts), "mapped_ha": list(counts.values())}).sort_values("class")
    df["share"] = df.mapped_ha / df.mapped_ha.sum()
    return df.reset_index(drop=True)


def stratified_estimate(weights: dict, ref: pd.DataFrame, total_ha: float, target: int,
                        map_col="map_class", ref_col="ref_class") -> dict:
    """Bias-corrected area of `target` (Olofsson et al. 2014, stratified estimator).

    weights: share of the area in each map class (stratum), summing to 1.
             Route B: from count_pixels(). Route A: from a large model-labelled random sample.
    ref:     reference sample, one row per sample point, with map class and reference class.
    total_ha: area of the whole region (state) in hectares.
    """
    est, var = 0.0, 0.0
    for h, W in weights.items():
        sub = ref[ref[map_col] == h]
        n_h = len(sub)
        if n_h == 0:
            continue
        p = (sub[ref_col] == target).mean()
        est += W * p
        if n_h > 1:
            var += W ** 2 * p * (1 - p) / (n_h - 1)
    se = np.sqrt(var)
    # accuracy of the target class from the same sample, area-weighted
    n_ij = pd.crosstab(ref[map_col], ref[ref_col])
    p_ij = n_ij.div(n_ij.sum(1), axis=0).mul(pd.Series(weights), axis=0).fillna(0)
    users = p_ij.loc[target, target] / p_ij.loc[target].sum() if target in p_ij.index and target in p_ij.columns else np.nan
    prods = p_ij.loc[target, target] / p_ij[target].sum() if target in p_ij.index and target in p_ij.columns else np.nan
    return {
        "area_ha": est * total_ha,
        "ci95_ha": 1.96 * se * total_ha,
        "share": est,
        "users_accuracy": users,
        "producers_accuracy": prods,
        "n_reference": len(ref),
    }
