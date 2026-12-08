# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A personal learning workspace for the **TESSERA Hands-On Learning Path v1.0** (`docs/tessera_learning_path_v1.0.md`). TESSERA publishes precomputed 128-dim embeddings per 10 m pixel per calendar year (2017–2025); the path goes from reading single pixels to a state-level safrinha (second-season) corn area estimate for Mato Grosso, Brazil.

**Use only `docs/tessera_learning_path_v1.0.md` as a reference.** Every other file in `docs/` is the user's personal reading: don't read it, cite it, follow its advice or follow "Review §…" pointers into it.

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

## Layout

| Path | Role |
|---|---|
| `docs/tessera_learning_path_v1.0.md` | The only reference: module instructions, Appendix A API cheat sheet, Appendix B troubleshooting. Read the relevant module before helping with it. |
| `docs/` (everything else) | The user's personal reading. Not a reference; don't use. |
| `scripts/mXX_*.py` | One hands-on script per module, `XX` = two-digit module number. The path says to put these in `notebooks/`; this repo uses `scripts/` and `notebooks/` stays empty. |
| `places.py` | Shared registry of named sample points (`Place` instances) that scripts import with `from places import *`. |
| `lib/places.py` | The `Place` / `_2DCoord` classes behind it. `Place.x` is lon, `Place.y` is lat. |
| `notebook.md` | Lab notebook: an **Insights** section and a **Sample points** table. The capstone report is built from it. |
| `outputs/module_N/` | Files each module writes (the path says `outputs/mXX/`; follow the repo). Gitignored. |
| `data/` | Downloaded inputs. Gitignored. |
| `capstone/` | `tcorn` package plus `config.example.yaml`, `configs/` (per-run YAMLs) and `data/{boundaries,labels}/` (gitignored). See below. |
| `commands.md` | The user's personal shell-command cheat sheet. |

How the pieces connect:

- `scripts/` and `places.py` import from the repo root (`places.py` itself imports `lib.places`), so scripts only work when the root is on `sys.path`, i.e. run with `python -m scripts.<name>` from the root.
- `places.py` and the `notebook.md` sample-points table describe the same points and must stay in sync: the table's last column gives each point's `places.py` name. New land-cover points follow `MT_<Class>_<Location>` (ASCII only, e.g. `MT_Savanna_Chapada_dos_Guimaraes`); the three older points (`MT_Sorriso_1`, `MT_Lago_de_Manso`, `South_Atlantic`) predate that convention.
- Later modules reuse earlier modules' outputs from `outputs/`, so don't delete or rename files there.

## Conventions and data gotchas

- Coordinates are **(lon, lat), lon first** everywhere: `_2DCoord(lon, lat)`, `probe(lon, lat, year)`, bboxes `(w, s, e, n)`. Swapped order is the most common bug (all-NaN results).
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

Paths in the config (`boundary_file: data/boundaries/...`, `workdir: runs/...`) are relative, so capstone code is meant to run from inside `capstone/`. `capstone/runs/` is not gitignored yet; add it before the first real run.

Class 0 is reserved for nodata in all class rasters. Full-state TESSERA for MT is >1 TB: develop on small boxes first.
