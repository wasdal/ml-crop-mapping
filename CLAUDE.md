# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A personal learning workspace for the **TESSERA Hands-On Learning Path** (`docs/tessera_learning_path.md`). TESSERA publishes precomputed 128-dim embeddings per 10 m pixel per calendar year (2017–2025); the path goes from reading single pixels to a state-level safrinha (second-season) corn area estimate for Mato Grosso, Brazil.

**Use only `docs/tessera_learning_path.md` as a reference.** Every other file in `docs/` is the user's personal reading: don't read it, cite it, follow its advice or follow "Review §…" pointers into it.

The user is working through the modules in order (Modules 0–1 done). Treat it as a learning project: the path asks the learner to **type code themselves** for Modules 1–4, so explain and guide rather than writing whole module solutions unless asked.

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
| `docs/tessera_learning_path.md` | The only reference: module instructions, Appendix A API cheat sheet, Appendix B troubleshooting. Read the relevant module before helping with it. |
| `docs/` (everything else) | The user's personal reading. Not a reference; don't use. |
| `scripts/mXX_*.py` | Python scripts, one per module step, `XX` = two-digit module number. |
| `notebooks/` | Jupyter notebooks (`.ipynb`), e.g. `notebooks/capstone.ipynb` for capstone steps C1–C5. |
| `places.py` | Shared registry of named sample points (`LandUse` instances; `South_Atlantic` stays a plain `Place`) that scripts import with `from places import *`. |
| `lib/places.py` | The `Place` / `_2DCoord` classes behind it, plus `LandUse`, a frozen dataclass with `id` (unique label: 3-letter class prefix + `_` + short place code, e.g. `FOR_FS`), `location`, `classes` (possible `LandUseClass` values) and `description`; `LandUse.abbrev` returns `id`. `Place.x` is lon, `Place.y` is lat. `Place.coords` gives `(lon, lat)` for `probe(*place.coords, year)`; `Place.abbrev` is a short label passed at creation. |
| `lib/distances.py` | Shared similarity helpers (`cosine(a, b)`), imported by scripts and notebooks as `from lib.distances import cosine`. |
| `lab-notebook.md` | Lab notebook: an **Insights** section and a **Sample points** table. The capstone report is built from it. (The path calls it `notebook.md`; follow the repo.) |
| `outputs/module_N/` | Files each module writes (the path says `outputs/mXX/`; follow the repo). Gitignored. |
| `data/` | Downloaded inputs. Gitignored. |
| `capstone/` | `tcorn` package plus `config.example.yaml`, `configs/` (per-run YAMLs) and `data/{boundaries,labels}/` (gitignored). See below. |
| `commands.md` | The user's personal shell-command cheat sheet. |

How the pieces connect:

- `scripts/`, `notebooks/` and `places.py` import from the repo root (`places.py` itself imports `lib.places`), so they only work when the root is on `sys.path`; for scripts that means running them with `python -m scripts.<name>` from the root.
- `places.py` and the `lab-notebook.md` sample-points table describe the same points and must stay in sync: the table's `id` column gives each point's `LandUse.id` and the last column its `places.py` name. New land-cover points follow `MT_<Class>_<Location>` (ASCII only, e.g. `MT_Savanna_Chapada_dos_Guimaraes`); the one exception is `South_Atlantic`, an open-ocean test point that predates the convention and is not in the table.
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
