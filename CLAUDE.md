# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A personal learning workspace for the **TESSERA Hands-On Learning Path v1.0** (`docs/tessera_learning_path_v1.0.md`). TESSERA publishes precomputed 128-dim embeddings per 10 m pixel per calendar year (2017–2025); the path goes from reading single pixels to a state-level safrinha (second-season) corn area estimate for Mato Grosso, Brazil. `docs/AI for Crop Classification ... Review.md` is the companion theory text ("Review §…" references point there).

The user is working through the modules in order (Module 0 done). Treat it as a learning project: the path asks the learner to **type code themselves** for Modules 1–4, so explain and guide rather than writing whole module solutions unless asked.

## Environment and commands

- Python ≥ 3.12, conda env `tessera`. `geotessera` is pinned to **0.11.1** (`requirements.txt`); method names changed across versions, so don't upgrade it or use APIs from other versions. Appendix A of the learning path is the API cheat sheet for this version.
- Use `GeoTesseraZarr` (streams pixels). The older `GeoTessera` class is deprecated and not used.
- No build, lint or test setup exists.

```bash
pip install -r requirements.txt
```

Run scripts from the repo root as modules, since they import the root-level `places.py`:

```bash
python -m scripts.m00_smoke
```

```bash
geotessera info
```

## Layout and conventions

- `scripts/mXX_*.py` — per-module hands-on scripts (the path calls the folder `notebooks/`; this repo uses `scripts/`).
- `places.py` (root) defines named sample points as `Place` objects; `lib/places.py` holds the `Place` / `_2DCoord` classes. Coordinates are **(lon, lat), lon first** — swapped order is the most common bug (all-NaN results).
- `notebook.md` is the lab notebook (findings, sample points per land-cover class). The capstone report is built from it; append insights there when asked.
- `outputs/` and `data/` are gitignored. Module outputs go in `outputs/module_N/`.
- `probe()` status values: `valid | water | nodata | outside`. Inland water gets ordinary embeddings; open ocean has no tiles.
- Data is stored per UTM zone; bboxes crossing the 54°W / 60°W seams come back half empty — use 0.1° tiles, `read_patch` or `export_geotiffs`.

## Capstone package (`capstone/tcorn`)

Pre-written companion code, **not yet run end to end** (Module 9 is where it gets run and debugged). Pipeline, driven by one YAML config per state+year (`capstone/config.example.yaml` → `configs/<UF>_<YEAR>.yaml`, loaded by `config.load`):

1. `aoi` — dissolved state boundary (EPSG:4326), 0.1° processing tiles tagged with UTM zone, random points.
2. `embed.sample` — adds 128 columns `e000..e127` to point tables via `sample_points`; writes chunked parquet parts and skips existing ones (resumable).
3. `model` — sklearn classifiers (`MODELS` dict: knn, logreg, rf, hgb, mlp) evaluated with spatial block CV (`GroupKFold`), never random CV.
4. `mapping.run` — `ProcessPoolExecutor` over tiles, one `GeoTesseraZarr` per worker; reads int8-quantized regions and dequantises in row blocks; writes 2-band uint8 GeoTIFFs (class, P(target)×250) under `utm<zone>/`, via a `.tmp.tif` rename so reruns resume.
5. `area` — pixel counting plus the stratified (Olofsson) bias-corrected area estimator with 95% CI.
6. `benchmark` — IBGE SIDRA queries for comparison.

Class 0 is reserved for nodata in all class rasters. Full-state TESSERA for MT is >1 TB: develop on small boxes first.
