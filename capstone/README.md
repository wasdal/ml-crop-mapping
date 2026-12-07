# tcorn: TESSERA second-season crop area pipeline

Companion code for the TESSERA Hands-On Learning Path (version 1.0). Written for geotessera 0.11.1.
**Not yet run end to end**: Module 9 of the learning path is where you run and debug it on a small area.

| Module | What it does |
|---|---|
| `tcorn/config.py` | Loads one YAML config per state and year |
| `tcorn/aoi.py` | State boundary, 0.1° processing tiles (with UTM zone), random points |
| `tcorn/embed.py` | TESSERA embeddings for point tables, resumable, saved to parquet |
| `tcorn/model.py` | Classifiers on embeddings, spatial block cross-validation, model comparison |
| `tcorn/mapping.py` | Wall-to-wall map: stream tiles, classify, write class + probability GeoTIFFs, resumable, parallel |
| `tcorn/area.py` | Pixel counting and the stratified (Olofsson) area estimator with 95% CI |
| `tcorn/benchmark.py` | IBGE SIDRA queries (check table and category codes first) |

Start: `cp config.example.yaml configs/MT_2024.yaml`, then follow the Capstone section of the learning path.
