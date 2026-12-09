# ml-crop-mapping

My working repo for the **TESSERA Hands-On Learning Path**: learning to map crops and estimate crop area from [TESSERA](https://github.com/ucam-eo/geotessera) satellite embeddings.

TESSERA is a foundation model that summarises a full year of Sentinel-1 and Sentinel-2 imagery for every 10 m pixel as 128 numbers (an *embedding*). Embeddings are precomputed for 2017–2025, so the work here is reading them, not running the model. The path goes from probing single pixels to a state-level estimate of **safrinha (second-season) corn area in Mato Grosso, Brazil**, with a 95% confidence interval, compared with official IBGE/CONAB statistics.

## Progress

| # | Module | Status |
|---|---|---|
| 0 | Set up the lab | ✅ done |
| 1 | First contact with an embedding | in progress |
| 2 | How TESSERA is built | |
| 3 | Getting data out: points, regions, patches, GeoTIFFs | |
| 4 | Seeing structure without labels | |
| 5 | Linking embeddings to the crop calendar | |
| 6 | Building reference labels | |
| 7 | Supervised classification with spatial cross-validation | |
| 8 | Transfer across years | |
| 9 | Scaling up: streaming, tiling, parallel work | |
| 10 | From map to hectares: area estimation | |
| C | Capstone: safrinha corn area, Mato Grosso | |

## Setup

Requires Python 3.12+. `geotessera` is pinned to 0.11.1 because its API changes between versions.

```bash
conda create -n tessera python=3.12 -y
conda activate tessera
pip install -r requirements.txt
```

Later modules also use scikit-learn, geopandas, matplotlib, pyyaml, joblib, pystac-client, planetary-computer, rioxarray and geobr (see Module 0 of the learning path).

Run scripts from the repo root:

```bash
python -m scripts.m00_smoke
```

## Layout

| Path | Contents |
|---|---|
| `docs/` | The learning path, plus background reading (crop classification review, Zarr notes) |
| `scripts/` | Python scripts, one per module step (`mXX_*.py`) |
| `notebooks/` | Jupyter notebooks |
| `places.py`, `lib/` | Named sample points (lon, lat) and shared helpers (e.g. cosine similarity) used across modules |
| `lab-notebook.md` | Lab notebook: findings and labelled sample points |
| `capstone/` | `tcorn` package for the capstone pipeline (not yet run end to end) |
| `data/`, `outputs/` | Inputs and module outputs, not tracked in git |
