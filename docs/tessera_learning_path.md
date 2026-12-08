# TESSERA Hands-On Learning Path

**From your first embedding to a state-level safrinha corn area estimate**

Prepared 3 December 2026 · geotessera 0.11.1 · TESSERA embeddings v1.1 (2017–2025)

Companion reading: [AI for Crop Classification and Crop Area Estimation: A Practitioner's Review (version 2)](https://claude.ai/artifact/E8bvtXnM3t67urrgNkxDDL). This path is the practice. The review is the theory. When a module says "Review §…", read that part of the review for background. Its glossary covers the terms used here.

---

## How to use this path

This is a workbook. Every module has the same shape:

| Part | What you do |
|---|---|
| **Goal** | One sentence on what you can do after the module |
| **Time** | A realistic estimate for one person working through the code |
| **Ideas you need** | Short, plain-language explanation. Only what the hands-on part needs |
| **Hands-on** | Numbered steps with code you type and run |
| **Exercises** | Tasks without a full solution. They are where most of the learning happens |
| **Checkpoint** | A file you must have produced and questions you must be able to answer. Don't move on until you pass it |

Rules that make this work:

1. **Type the code. Don't paste it.** At least for Modules 1–4. You will remember the API far better.
2. **Keep a lab notebook.** One markdown file, `notebook.md`, where you write what you ran, what you saw and what surprised you. The capstone report at the end is built from it.
3. **Keep every output.** Each module writes into `outputs/mXX/`. Later modules reuse earlier outputs.
4. **Small areas first.** Every module works on a small box (a few km) until Module 9. TESSERA for all of Mato Grosso is more than 1 TB, so mistakes at full scale are expensive.

### The map of the path

| # | Module | Time | You will produce |
|---|---|---|---|
| 0 | Set up your lab | 2 h | Working environment, project folder, first pixel |
| 1 | First contact with an embedding | 3 h | Similarity table of 6 land-cover pixels |
| 2 | How TESSERA is built, and what that means for you | 4 h | Your own dequantiser, a storage budget for your state |
| 3 | Getting data out: points, regions, patches, GeoTIFFs | 4 h | A GeoTIFF in QGIS, a zone-seam test |
| 4 | Seeing structure without labels | 4 h | PCA false-colour map, clusters, a similarity search map |
| 5 | Linking embeddings to the crop calendar | 5 h | NDVI curves explaining each cluster |
| 6 | Building reference labels | 8 h | 300+ labelled points with a written protocol |
| 7 | Supervised classification done properly | 6 h | Model comparison table with spatial cross-validation |
| 8 | Time: transfer across years | 4 h | Year-to-year accuracy matrix |
| 9 | Scaling up: streaming, tiling, parallel work | 4 h | A resumable tile pipeline on 25 tiles |
| 10 | From map to hectares: area estimation | 6 h | Bias-corrected area with a 95% confidence interval |
| 11 | Going further: patches, fine-tuning, v2 | optional | Your choice |
| C | **Capstone: safrinha corn area, Mato Grosso** | 30–50 h | Report, map, area estimate, comparison with IBGE/CONAB/IMEA |

Total: roughly 50 hours of modules plus the capstone. Modules 0–4 can be done in a week of evenings. Module 6 (labels) is the one people underestimate.

### What was checked while writing this

- The geotessera API calls in Modules 0–4 and 9 were run against the live TESSERA v1.1 store on 3 December 2026, using pixels in Mato Grosso. The timings quoted come from those runs.
- Code that touches other services (Microsoft Planetary Computer for Sentinel-2, MapBiomas, IBGE SIDRA, geobr) uses their standard public APIs, but could not be run from the environment this was written in. Expect to fix small things there. Those blocks are marked **(not run here)**.
- The capstone package in `capstone/` was written for this path but has **not been run end to end yet**. Running it on a small area is part of Module 9.

---

## Module 0 — Set up your lab

**Goal:** a Python environment that can read TESSERA, a project folder you will keep for the whole path, and one embedding printed on screen.

**Time:** 2 hours.

### Ideas you need

- **TESSERA** is a foundation model. It read a whole year of Sentinel-1 radar and Sentinel-2 optical images for every 10 m pixel on Earth and summarised each pixel-year as **128 numbers**: the *embedding*.
- These embeddings were already computed for **2017 to 2025** and are published as a cloud store. You don't run the model. You read its output, the way you would read a satellite image.
- **geotessera** is the official Python library for reading them. Version 0.11.1 (20 November 2026) needs **Python 3.12 or newer**. Its main class is `GeoTesseraZarr`, which streams only the pixels you ask for. The older `GeoTessera` class (NPY tile downloads) is deprecated, so this path does not use it.

### Hands-on

**Step 1. Create the environment.** With conda (you have miniconda):

```bash
conda create -n tessera python=3.12 -y
conda activate tessera
pip install "geotessera==0.11.1" scikit-learn geopandas matplotlib pyyaml joblib \
            pystac-client planetary-computer rioxarray jupyterlab requests geobr
```

Pin the geotessera version for the whole path. The library is moving fast (0.7 to 0.11 in 2026) and method names have changed between versions. Upgrade on purpose, not by accident.

**Step 2. Create the project folder.**

```bash
mkdir -p ~/learning/tessera/{outputs,data,scripts,notebooks,capstone}
cd ~/learning/tessera
echo "# TESSERA lab notebook" > notebook.md
```

Copy the `capstone/` folder that came with this path into `~/learning/tessera/capstone/`.

Python scripts (`.py`) go in `scripts/`, one per module step, named `mXX_<topic>.py`. Jupyter notebooks (`.ipynb`) go in `notebooks/`.

**Step 3. Smoke test.** Create `scripts/m00_smoke.py`:

```python
from geotessera import GeoTesseraZarr

gt = GeoTesseraZarr()
print("Years available:", gt.years)
print("Dataset:", gt.dataset)

# A soybean/corn area near Sorriso, Mato Grosso (lon, lat — always lon first!)
vec, status = gt.probe(-55.71, -12.55, year=2024)
print(status, vec.shape, vec[:8])
```

Run it from the project folder:

```bash
python -m scripts.m00_smoke
```

Running it as a module (`-m`) keeps the project folder on Python's import path, so later scripts can import shared files from it. You should see something like:

```
Years available: [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
Dataset: Dataset(version='1.1', variant='dclimate', description='Complete global run', ...)
valid (128,) [ 2.03  0.16 -0.74 -0.94  1.21 ...]
```

The first call takes a few seconds because the library caches a small manifest (tens of MB, under `~/.cache/geotessera`). Later calls are faster.

**Step 4. Learn the CLI exists.**

```bash
geotessera info
geotessera coverage --country Brazil --year 2024 --output outputs/m00/coverage_br_2024.png
```

### Exercises

1. Probe the same Sorriso pixel for every year from 2017 to 2025. Are all nine `valid`? Write the result in your notebook.
2. Probe a point in the middle of a large lake or reservoir (for example Lago de Manso, around -55.75, -14.87). What status do you get? Why might the library treat water differently from a missing pixel?
3. Probe a point in the Atlantic Ocean 200 km off the coast. Compare with exercise 2.

### Checkpoint

- [x] `m00_smoke.py` runs and prints a 128-number vector.
- [x] Your notebook lists the status for 9 years at Sorriso, a lake and the ocean.
- [x] You can say, in one sentence, what one embedding represents (one pixel, one calendar year, 128 numbers).

---

## Module 1 — First contact with an embedding

**Goal:** develop a feel for what the 128 numbers do. Similar places give similar vectors. Different places give different ones.

**Time:** 3 hours.

### Ideas you need

- An individual number in an embedding has **no fixed meaning**. Dimension 17 is not "greenness". Only **distances and directions between vectors** mean something.
- Two common ways to compare vectors:
  - **Euclidean distance**: how far apart the two points are in 128-dimensional space.
  - **Cosine similarity**: how much they point in the same direction, from -1 to 1. Most TESSERA work uses this.
- TESSERA was trained so that the *same* pixel, observed through different random subsets of the year's images, gets the *same* embedding. So **the embedding captures the stable character of a pixel-year: its land cover and how it changed through the season**.

### Hands-on

**Step 1. Pick six pixels.** Open Google Earth Pro or Google Maps satellite view and find, in Mato Grosso, one clear example of each:

| Code | Land cover | Hint |
|---|---|---|
| A1, A2 | Two different soybean fields, 50+ km apart | Large regular fields around Sorriso, Lucas do Rio Verde, Sapezal |
| P | Pasture | Lighter green, irregular, often with cattle trails |
| F | Amazon forest | North of the state, e.g. around Alta Floresta |
| C | Cerrado | Natural savanna, e.g. Chapada dos Guimarães |
| W | Water | A reservoir |

Write their (lon, lat) in your notebook.

**Step 2. Compare them.** `scripts/m01_similarity.py`:

```python
import numpy as np
import pandas as pd
from geotessera import GeoTesseraZarr

gt = GeoTesseraZarr()
points = {           # replace with your own coordinates
    "A1": (-55.71, -12.55),
    "A2": (-58.75, -13.40),
    "P":  (-56.00, -15.50),
    "F":  (-56.10, -9.90),
    "C":  (-55.80, -15.40),
    "W":  (-55.75, -14.87),
}
names = list(points)
X = gt.sample_points([points[n] for n in names], year=2024)
print("NaN rows:", np.isnan(X).any(axis=1))

def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

sim = pd.DataFrame([[cosine(X[i], X[j]) for j in range(len(names))] for i in range(len(names))],
                   index=names, columns=names).round(2)
print(sim)
sim.to_csv("outputs/m01/similarity_2024.csv")
```

**Step 3. Read the table.** You should find A1 and A2 much more similar to each other than either is to F, P or C. If W came back as NaN, that is the water behaviour from Module 0.

**Step 4. Same place, different years.** Compare A1 in 2023 and 2024, and F in 2023 and 2024:

```python
for name in ["A1", "F"]:
    v = {y: gt.sample_points([points[name]], year=y)[0] for y in (2022, 2023, 2024)}
    print(name, "2023 vs 2024:", round(cosine(v[2023], v[2024]), 3),
                "2022 vs 2024:", round(cosine(v[2022], v[2024]), 3))
```

Forest should stay very stable from year to year. A crop field changes more, because the crop sequence changes (soy then corn one year, soy then cotton or fallow the next). **This is your first sign that the embedding carries the second-season signal.**

### Exercises

1. Add 4 more points: a second pasture, a second forest, a sugarcane field and a town. Does the table still make sense?
2. For A1, sample a 5×5 block of neighbouring pixels (10 m apart; use 0.0001° steps). How similar are neighbours within one field? What happens at a field edge?
3. Plot the 128 values of A1, A2 and F as three lines on one chart. Can you see why "dimension 17 = something" is not a useful way to think?

### Checkpoint

- [ ] `outputs/m01/similarity_2024.csv` exists.
- [ ] You can explain why A1–A2 similarity is high even though they are 300 km apart.
- [ ] You found that crop pixels change more between years than forest pixels, and you can say why.

---

## Module 2 — How TESSERA is built, and what that means for you

**Goal:** understand the model just well enough to predict its strengths and failure modes, and to do storage arithmetic for any state.

**Time:** 4 hours (half reading, half hands-on).

### Ideas you need

**What goes in** (per 10 m pixel, one calendar year, January to December):

| Source | What | Notes |
|---|---|---|
| Sentinel-2 L2A | 10 bands: B04, B02, B03, B08, B8A, B05, B06, B07, B11, B12 | Every cloud-free observation of the year |
| Sentinel-1 | VV and VH, ascending and descending orbits | Radar sees through clouds, which matters in the rainy season when the soybean and safrinha crops grow |

**How it learns** (no labels at all):

- The model sees two different random subsets of the same pixel's observations and is trained to give the same output for both (a method called **Barlow Twins**). It also learns to keep the 128 output dimensions uncorrelated, so each carries different information.
- The result: the embedding describes *what happened in the pixel during the year*, and is not much affected by which dates happened to be cloud-free.
- v1.1 (the embeddings you are reading) uses **all valid observations** of the year. v1.0 sampled 40 dates.

**How it is stored:**

- Each pixel's 128 numbers are stored as **int8** (whole numbers from -128 to 127) plus **one float scale per pixel**. Real value = int8 × scale. That cuts storage to a quarter of float32.
- Scale = NaN means water. Scale = +inf means no data.
- Data are stored on the native **UTM grid** of each 6°-wide zone. Mato Grosso spans **zones 20, 21 and 22** (seams at 60°W and 54°W).

**What this means for crop work:**

1. **One embedding per calendar year.** Safrinha corn is planted January–March and harvested June–August of the *same* year, so the year-Y embedding contains the whole safrinha season. It also contains the end of the soybean crop (harvested January–February Y) and the start of the next soybean (sown September–November Y). See Module 5.
2. **No dates inside.** You cannot ask TESSERA "what was the NDVI on 15 April". If you need a date, go back to Sentinel-2.
3. **Pixel-wise.** TESSERA has no idea of fields or neighbours. Any spatial smoothing is yours to add.
4. **Annual summaries are labels' best friend.** Because a whole year is compressed, a simple classifier (even logistic regression) on top often works very well. The TESSERA papers report state-of-the-art results with small task heads and few labels.

**Versions** (as of December 2026):

| Version | Status | Use it for |
|---|---|---|
| v1.1 | Global embeddings, 2017–2025, streamed by default | **Everything in this path** |
| v2 | Weights released (Nano 1.07M, Small 7.11M, Medium 21.03M, Large 43.83M parameters; 2B teacher). Embeddings 128-d with **Matryoshka** prefixes (16/32/64/128). Global v2 embeddings for 2017–2025 are planned but not yet published; regional ones only on request | Module 11, and a future rerun of the capstone |

*Matryoshka* means the first 16 numbers of a v2 embedding are already a good small embedding on their own (the v2 paper reports 92% of full performance at 1/8 of the storage). That will make state-wide work 8× cheaper once v2 embeddings exist for Brazil.

Read: TESSERA v1 paper (arXiv 2506.20380), sections on method and downstream tasks; TESSERA v2 paper (arXiv 2607.03949), abstract and Matryoshka section. Review §on foundation models and embeddings.

### Hands-on

**Step 1. Read raw int8 data and dequantise it yourself.** `scripts/m02_quant.py`:

```python
import numpy as np
from geotessera import GeoTesseraZarr

gt = GeoTesseraZarr()
bbox = (-55.80, -12.60, -55.75, -12.55)  # ~5 x 5 km near Sorriso

emb_q, scales, transform, crs = gt.read_region_quantized(bbox, year=2024)
emb_f, transform2, crs2 = gt.read_region(bbox, year=2024)

print("int8:", emb_q.shape, emb_q.dtype, "scales:", scales.shape, scales.dtype)
print("float:", emb_f.shape, emb_f.dtype, "CRS:", crs)
print(transform)

# Your own dequantiser
mine = emb_q.astype(np.float32) * scales[..., None]
mine[~np.isfinite(scales)] = np.nan
print("max difference vs library:", np.nanmax(np.abs(mine - emb_f)))
print("share of water/no-data pixels:", (~np.isfinite(scales)).mean())
```

When run for this path, the box came back as 556 × 546 pixels in EPSG:32621 (UTM zone 21S), with values roughly between -13 and +12. Your max difference should be 0 or tiny.

**Step 2. Measure bytes.** Print `emb_q.nbytes` and `emb_f.nbytes`. Confirm the 4× ratio.

**Step 3. Storage budget for a state.** Use the library's dry run, which estimates without downloading:

```python
MT_BBOX = (-61.64, -18.05, -50.22, -7.35)    # Mato Grosso bounding box
for e in gt.export_geotiffs(MT_BBOX, 2024, "outputs/m02/dry", dry_run=True):
    print(e["zone"], e["width"], e["height"], round(e["uncompressed_bytes"] / 1e12, 2), "TB float32")
```

For this path the result was: zone 20 1.14 TB, zone 21 4.02 TB, zone 22 2.53 TB, total **7.7 TB as float32 for the bounding box**. Now do the arithmetic yourself:

- Mato Grosso's real area is about 903,000 km² = 9.03 × 10⁹ pixels of 10 m.
- At int8: 9.03 × 10⁹ × 128 bytes ≈ **1.16 TB**. At float32: about 4.6 TB.
- Cropland is about a quarter to a third of the state. Cropland-only int8 ≈ 0.3–0.4 TB.

### Exercises

1. Repeat the budget for Paraná, Goiás and Mato Grosso do Sul (find their areas). Write a small function `budget(area_km2, depth=128, bytes_per_value=1)`.
2. Redo the budget for v2 at Matryoshka depth 16. How small does Mato Grosso get?
3. In one paragraph in your notebook: if a farmer sows corn in late March after a late soybean harvest, and harvests it in September, is that crop inside the 2024 embedding? What about a soybean field sown in October 2024?

### Checkpoint

- [ ] Your dequantiser matches the library.
- [ ] You can state, with numbers, why you will **not** download all of Mato Grosso as float32.
- [ ] You can explain the calendar-year issue for safrinha in two sentences.

---

## Module 3 — Getting data out: points, regions, patches, GeoTIFFs

**Goal:** master the five ways to read TESSERA and know which to use when.

**Time:** 4 hours.

### Ideas you need

| Method | Input | Returns | Use it for |
|---|---|---|---|
| `probe(lon, lat, year)` | one point | `(vector, status)`; status `valid`, `water`, `nodata` or `outside` | Debugging, checking coverage |
| `sample_points(coords, year)` | list of (lon, lat) | `(N, 128)` float32, NaN rows where no data | **Training and reference samples**. The workhorse |
| `read_region(bbox, year)` | (min_lon, min_lat, max_lon, max_lat) | `(H, W, 128)` float32, transform, crs | Small areas you want as an array |
| `read_region_quantized(bbox, year)` | same | int8 array, scales, transform, crs | Same, at a quarter of the memory |
| `iter_region(bbox, year, strip_rows=512)` | same | generator of row strips | Large areas without holding everything in memory |
| `read_patch(lon, lat, year, size_px)` | centre point | exactly `size_px × size_px × 128` | Fixed-size chips for deep learning (Module 11) |
| `export_geotiffs(bbox, year, out_dir, bands=...)` | WGS84 bbox | one GeoTIFF per UTM zone | QGIS, GDAL, sharing |

Three traps:

1. **lon before lat.** Always. Every geotessera call takes (lon, lat).
2. **Outputs are in UTM, not in lat/lon.** `read_region` returns pixels on the native UTM grid of the zone that holds the bbox centre. Nothing is reprojected.
3. **Zone seams.** A bbox that crosses 54°W or 60°W is read from the centre zone only, so part of it comes back empty. `read_patch` merges zones; `export_geotiffs` writes one file per zone. The capstone avoids the problem with 0.1° tiles: since 54 and 60 are multiples of 0.1, every tile sits inside exactly one zone.

Speeds measured for this path (home-type connection, single process): one 0.1° tile (about 11 × 11 km, 1.2 million pixels) in about 6 s with `read_region_quantized`; 300 nearby points in about 3 s; 2,000 points spread over 700 km in about 20 s (roughly 100 points per second).

### Hands-on

**Step 1. Export a GeoTIFF and open it in QGIS.**

```bash
geotessera download --bbox '-55.85,-12.65,-55.65,-12.45' --year 2024 --bands 0,1,2 \
                    --output outputs/m03/sorriso_rgb/
geotessera visualize outputs/m03/sorriso_rgb/ outputs/m03/sorriso_pca.tif
```

Open both in QGIS over a satellite basemap (QuickMapServices plugin, or XYZ Tiles with Google/Esri imagery). Notice that field boundaries are sharp even though TESSERA never saw a field boundary.

**Step 2. The same in Python.**

```python
files = gt.export_geotiffs((-55.85, -12.65, -55.65, -12.45), 2024, "outputs/m03/full128/")
print(files)          # tessera_2024_utm21.tif, 128 float32 bands
```

Open it with rasterio and check `src.count`, `src.crs`, `src.nodata`.

**Step 3. The seam test.**

```python
bbox_seam = (-54.05, -13.05, -53.95, -12.95)   # crosses 54°W
m, t, crs = gt.read_region(bbox_seam, 2024)
print("read_region:", m.shape, crs, "NaN share:", np.isnan(m[..., 0]).mean())

p, tp, crsp = gt.read_patch(-54.0, -13.0, 2024, size_px=1000)
print("read_patch:", p.shape, "NaN share:", np.isnan(p[..., 0]).mean())

files = gt.export_geotiffs(bbox_seam, 2024, "outputs/m03/seam/")
print(files)          # expect two files: utm21 and utm22
```

Write in your notebook what each method did with the seam.

**Step 4. Streaming.**

```python
rows = 0
for block, t, crs in gt.iter_region((-55.80, -12.70, -55.70, -12.60), 2024, strip_rows=256):
    rows += block.shape[0]       # process each strip here, then let it go
print("rows streamed:", rows)
```

### Exercises

1. Time `read_region` vs `read_region_quantized` vs `iter_region` for the same 0.1° tile. Which is fastest? Which uses the least memory?
2. Sample 1,000 random points in a 1° box and time it. Then the same 1,000 points spread over the whole state. Explain the difference (hint: each read fetches a chunk of the store; nearby points share chunks).
3. Using `export_geotiffs(..., dry_run=True)`, estimate the float32 size of your favourite municipality.

### Checkpoint

- [ ] You opened a TESSERA GeoTIFF in QGIS over imagery.
- [ ] You can explain what happens at a UTM seam with `read_region`, `read_patch` and `export_geotiffs`.
- [ ] You know which method to use for (a) 500 labelled points, (b) a 5 km box, (c) a whole state.

---

## Module 4 — Seeing structure without labels

**Goal:** use PCA, clustering and similarity search to explore a region before you have a single label. These are also your best tools for *finding* places to label.

**Time:** 4 hours.

### Ideas you need

- **PCA** squeezes 128 dimensions into 3 that you can show as red, green and blue. Pixels that look the same colour have similar embeddings.
- **k-means** groups pixels into k clusters with similar embeddings. Clusters are not classes, but in agricultural areas they often line up with crop sequences.
- **Similarity search**: take the embedding of one field you know, and compute its cosine similarity with every pixel. You get a map of "places like this one". With TESSERA, this alone often gives a usable first map of a crop.

### Hands-on

Work in a 20 × 20 km box with lots of agriculture, e.g. around Lucas do Rio Verde: `BOX = (-56.05, -13.15, -55.85, -12.95)`.

**Step 1. PCA false colour.** `scripts/m04_unsupervised.py`:

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.cluster import MiniBatchKMeans
from geotessera import GeoTesseraZarr

gt = GeoTesseraZarr()
BOX = (-56.05, -13.15, -55.85, -12.95)
emb, transform, crs = gt.read_region(BOX, year=2024)
H, W, D = emb.shape
flat = emb.reshape(-1, D)
ok = np.isfinite(flat).all(axis=1)

pca = PCA(n_components=10).fit(flat[ok][::20])          # fit on a 5% subsample
print("explained variance:", pca.explained_variance_ratio_.round(3))
pcs = np.full((flat.shape[0], 3), np.nan, np.float32)
pcs[ok] = pca.transform(flat[ok])[:, :3]
lo, hi = np.nanpercentile(pcs, [2, 98], axis=0)
rgb = np.clip((pcs - lo) / (hi - lo), 0, 1).reshape(H, W, 3)
plt.imsave("outputs/m04/pca_rgb.png", np.nan_to_num(rgb))
```

**Step 2. Clusters.**

```python
km = MiniBatchKMeans(n_clusters=8, random_state=0, n_init=3).fit(flat[ok][::10])
labels = np.full(flat.shape[0], -1)
labels[ok] = km.predict(flat[ok])
plt.imsave("outputs/m04/clusters_k8.png", labels.reshape(H, W), cmap="tab10")
```

**Step 3. Similarity search from one field.** Find a field you believe is soy→corn (in Module 5 you will check). Put its centre in `seed`:

```python
seed = (-55.95, -13.05)                         # replace with your field
q = gt.sample_points([seed], year=2024)[0]
qn = q / np.linalg.norm(q)
fn = flat / np.linalg.norm(flat, axis=1, keepdims=True)
sim = (fn @ qn).reshape(H, W)
plt.imsave("outputs/m04/similarity.png", sim, cmap="magma", vmin=0.5, vmax=1)
```

Better: use the *average* embedding of 10–20 pixels inside the field as the query. It is less noisy.

**Step 4. Save georeferenced versions** so you can overlay them in QGIS:

```python
import rasterio
with rasterio.open("outputs/m04/clusters_k8.tif", "w", driver="GTiff", height=H, width=W, count=1,
                   dtype="int16", crs=crs, transform=transform, nodata=-1) as dst:
    dst.write(labels.reshape(H, W).astype("int16"), 1)
```

### Exercises

1. Try k = 4, 8, 16. At which k do the agricultural fields split into two or three distinct groups? Overlay on imagery and guess what they are.
2. Threshold your similarity map at 0.85, 0.90, 0.95. Count the pixels above each threshold and convert to hectares (1 pixel = 0.01 ha). How sensitive is the "area" to the threshold? **Remember this number. It is why Module 10 exists.**
3. Run the same clustering on 2023 for the same box. Do fields change cluster between years? That is crop rotation showing up.

### Checkpoint

- [ ] `pca_rgb.png`, `clusters_k8.tif` and `similarity.png` exist and you have looked at them over imagery.
- [ ] You have a list of 3–5 candidate field types you saw in the clusters, written in your notebook.
- [ ] You can explain why a threshold-based area is not a reliable area estimate.

---
## Module 5 — Linking embeddings to the crop calendar

**Goal:** connect what you see in TESSERA clusters to what actually grew, using Sentinel-2 NDVI time series. This is the skill that lets you label second-season crops.

**Time:** 5 hours.

### Ideas you need

**The Mato Grosso double-cropping calendar** (typical; dates shift each year with the rains):

| Crop | Sown | Peak green | Harvest | NDVI shape inside calendar year Y |
|---|---|---|---|---|
| Soybean (crop year Y-1/Y) | Sep–Nov Y-1 | Dec Y-1 – Jan Y | Jan–Mar Y | High in January, drops sharply at harvest |
| **Safrinha corn** | Jan–early Mar Y | Mar–Apr | Jun–Aug Y | Second peak in Mar–Apr, then dries down in May–June |
| Second-season cotton | Jan–Feb Y | Apr–May | Jul–Sep Y | Second peak slightly later and **longer**, stays green into June–July, then defoliation |
| Millet, sorghum, brachiaria (cover/other) | Feb–Apr Y | Apr–May | Often not harvested | Lower second peak; brachiaria can stay greenish into the dry season |
| Single crop / fallow after soy | — | — | — | Drops after soy harvest and stays low (weeds may give a weak bump) |
| Next soybean (crop year Y/Y+1) | Sep–Nov Y | — | — | Rise at the very end of year Y |
| Pasture | — | — | — | Green in the rains, browner in the dry season, no sharp drops |

So a soy→corn pixel in year Y shows: high (soy) → sharp drop (Jan–Feb harvest) → second peak (corn) → dry-down (May–Jul) → bare (Aug–Sep) → rise (next soy). TESSERA compresses exactly this sequence into 128 numbers.

**The hardest pair is corn vs cotton.** Both are sown right after soy. Cotton differs in: a slightly later and broader peak, greenness lasting longer into the dry season, a harvest 1–2 months later, and very different field operations (defoliation). Radar (in TESSERA) and the red-edge and SWIR bands help. Expect most of your classification errors to be between these two.

**A Sentinel-2 detail that bites:** from 25 January 2022, Sentinel-2 L2A products (processing baseline 04.00) add an offset of 1,000 to reflectance values. If you mix older and newer scenes without removing it, NDVI is wrong. The code below handles it.

### Hands-on

**Step 1. NDVI time series for a point** (not run here). `scripts/m05_ndvi.py`:

```python
# pip install odc-stac
import numpy as np
import pandas as pd
import pystac_client
import planetary_computer
import odc.stac

cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",
                                modifier=planetary_computer.sign_inplace)

def ndvi_series(lon, lat, start="2023-09-01", end="2024-12-31", half=0.0003):
    """Median NDVI of a ~60 m box around a point, cloud-masked with the SCL layer."""
    bbox = [lon - half, lat - half, lon + half, lat + half]
    items = cat.search(collections=["sentinel-2-l2a"], bbox=bbox,
                       datetime=f"{start}/{end}",
                       query={"eo:cloud_cover": {"lt": 80}}).item_collection()
    ds = odc.stac.load(items, bands=["B04", "B08", "SCL"], bbox=bbox,
                       crs="EPSG:4326", resolution=0.0001, groupby="solar_day").load()
    red = ds.B04.astype("float32")
    nir = ds.B08.astype("float32")
    # remove the +1000 offset introduced on 2022-01-25 (processing baseline 04.00)
    new = (ds.time >= np.datetime64("2022-01-25")).values
    red[new] -= 1000
    nir[new] -= 1000
    clear = ds.SCL.isin([4, 5])                    # 4 = vegetation, 5 = bare soil
    ndvi = ((nir - red) / (nir + red)).where(clear)
    s = ndvi.median(dim=["latitude", "longitude"]).to_series().dropna()
    return s[(s > -0.2) & (s < 1)]

s = ndvi_series(-55.95, -13.05)
ax = s.plot(marker=".", figsize=(10, 3), title="NDVI")
ax.figure.savefig("outputs/m05/ndvi_point.png", dpi=120)
```

Note the window: September of year Y-1 to December of year Y. Showing the soybean that preceded the safrinha makes the double peak easy to read.

**Step 2. Explain your clusters.** Take your k = 8 clusters from Module 4. For each cluster, pick 5 random pixels, get their NDVI series and plot them together. Write a one-line interpretation per cluster in your notebook, for example: "cluster 3 = soy then second crop peaking in April, drying in June → probably corn".

**Step 3. An NDVI-only rule, as a baseline.** For each pixel series, compute:

- `soy_peak` = max NDVI from November Y-1 to February Y
- `second_peak` = max NDVI from March to May Y
- `late_green` = mean NDVI in June–July Y

A simple rule such as `second_peak > 0.6 and late_green < 0.45` → corn, `second_peak > 0.6 and late_green >= 0.45` → cotton candidate, is crude but teaches you what separates the classes. You will compare it against TESSERA in Module 7.

### Exercises

1. Find one field you are confident is cotton (large cotton areas around Sapezal, Campo Novo do Parecis, Campo Verde). Plot its NDVI next to a corn field. Write down the three differences you see.
2. Pick a field and plot its NDVI over three crop years (2022, 2023, 2024). Did the second crop change? Then check its TESSERA embedding similarity between those years (Module 1, Step 4). Does the embedding change when the second crop changes?
3. Count how many clear Sentinel-2 observations you got for January–March 2024. Why does that matter for optical-only methods, and why is TESSERA less affected?

### Checkpoint

- [ ] An NDVI chart for at least one corn field and one cotton field, with the differences written down.
- [ ] Each of your k-means clusters has an interpretation in your notebook.
- [ ] You can draw, from memory, the NDVI curve of a soy→corn pixel across calendar year Y.

---

## Module 6 — Building reference labels

**Goal:** create a set of labelled points that is good enough to train a model *and* to estimate area honestly. Labels are where crop-mapping projects succeed or fail.

**Time:** 8 hours (it is worth it).

### Ideas you need

**Two different jobs, two different samples:**

| Sample | Purpose | How it is chosen | Size for the capstone |
|---|---|---|---|
| **Training sample** | Teach the model | Any way that helps: clusters, similarity search, known fields, active learning | 500–2,000 points |
| **Reference (validation) sample** | Measure accuracy and correct area | **Probability sampling only** (random or stratified random), chosen *before* you look at the labels, never used for training | 500–1,000 points |

Mixing these up is the single most common error in area estimation (Review §on accuracy assessment and area estimation). Keep them in two separate files from day one.

**The legend for the capstone** (keep it this simple):

| Code | Class | Rule |
|---|---|---|
| 1 | Safrinha corn | Soy (or other first crop) followed by a second crop with the corn NDVI shape, harvested by ~August |
| 2 | Second-season cotton | Second crop with the cotton shape (later, longer) |
| 3 | Other second crop | Millet, sorghum, brachiaria, sunflower, beans, etc. |
| 4 | Single crop / fallow | One crop in the season, nothing after |
| 5 | Non-crop | Pasture, forest, cerrado, water, urban, everything else |

Single-season cotton (sown December) usually falls in 4 by this rule; note it in a comment column if you see it.

**What you label from:** the Sentinel-2 NDVI curve (Module 5) is the primary evidence. High-resolution imagery (Google Earth Pro historical imagery, Esri Wayback) helps confirm it is cropland and shows field boundaries. Optional extra sources:

- **MapBiomas** (latest collection): good to mask non-crop and to find soybean and cotton areas, but remember it maps the first crop cycle and has no corn class (Review §on existing products).
- **Simoes et al. 2020**, Mato Grosso land-use maps 2001–2017 with 1,892 field samples (Scientific Data, doi 10.1038/s41597-020-0371-4; data on PANGAEA doi 10.1594/PANGAEA.899706). Its classes include soy-corn and soy-cotton. Samples are from 2000–2015 and the maps are MODIS 250 m, so treat them as *hints for where to look*, not as labels for 2024.
- **CONAB** agricultural mapping of second-season crops (available on request through gov.br) and **IMEA** regional reports: useful to know which regions grow mostly corn vs cotton.

### Hands-on

**Step 1. Write your labelling protocol** in `data/labels/PROTOCOL.md` before labelling anything: the legend above, the decision rules, what counts as "unsure", and how you handle field edges (rule: if the 30 × 30 m around the point is not one class, label it but set confidence = low). Keep it to one page.

**Step 2. Draw the reference sample first** (it must not depend on anything you learn later). For the learning box from Module 4, draw 300 simple random points. In the capstone you will use the stratified version.

```python
import sys
sys.path.insert(0, "capstone")
import geopandas as gpd
from shapely.geometry import box
from tcorn import aoi

region = gpd.GeoDataFrame(geometry=[box(-56.05, -13.15, -55.85, -12.95)], crs=4326)
ref = aoi.random_points(region, 300, seed=42)
ref["ref_class"] = None
ref["confidence"] = None
ref["comment"] = None
ref.to_file("data/labels/m06_reference.gpkg")
```

**Step 3. Make a labelling sheet per point.** For each point, save a PNG with its NDVI curve (Module 5) and, optionally, the PCA colour of a small window around it. Then label in a spreadsheet (`point_id, ref_class, confidence, comment`) or directly in QGIS by editing the GeoPackage attribute table with the PNGs open next to it.

```python
import matplotlib.pyplot as plt
for r in ref.itertuples():
    s = ndvi_series(r.geometry.x, r.geometry.y)   # from Module 5
    fig, ax = plt.subplots(figsize=(8, 2.5))
    s.plot(ax=ax, marker=".")
    ax.set_ylim(-0.1, 1)
    ax.set_title(f"point {r.point_id}  ({r.geometry.x:.4f}, {r.geometry.y:.4f})")
    fig.savefig(f"data/labels/sheets/{r.point_id:04d}.png", dpi=90)
    plt.close(fig)
```

**Step 4. Training labels, the fast way.** Here TESSERA helps you label:

1. Run k-means (k = 20) on a sample of embeddings from cropland.
2. For each cluster, label the 5 pixels closest to the cluster centre (their NDVI curves are usually clear).
3. Train a quick model (Module 7), predict on 5,000 unlabelled points, and label the 50 points where the model is **least confident** (lowest top probability). This is *active learning*: you spend your time where the model is confused, which is usually corn vs cotton and corn vs other second crops.
4. Repeat step 3 two or three times.

Save training labels to `data/labels/m06_training.gpkg` with the same columns plus `source` (cluster / active / manual).

**Step 5. Quality control.**

- Relabel a random 10% of your points a week later without looking at your first labels. Compute your own agreement rate. Below 90% means your protocol needs sharper rules.
- Check that no training point is within 500 m of a reference point (otherwise accuracy will look better than it is).

### Exercises

1. Label the 300 reference points. Time yourself. How many per hour? Use that to plan the capstone.
2. What share of your reference points is class 1? With 300 random points and, say, 8% corn, how many corn points do you get? Is that enough to measure corn accuracy? (This is why the capstone uses stratified sampling.)
3. Do one round of active learning and compare the class mix of the active-learning points to the random points.

### Checkpoint

- [ ] `PROTOCOL.md`, 300 labelled reference points and at least 300 training points, in separate files.
- [ ] A self-agreement rate from your 10% relabel.
- [ ] You can explain why the reference sample must be random and kept apart from training.

---

## Module 7 — Supervised classification done properly

**Goal:** train classifiers on embeddings, compare them honestly with spatial cross-validation, and understand where they fail.

**Time:** 6 hours.

### Ideas you need

- With good embeddings, **the classifier matters less than the labels**. Logistic regression and k-nearest neighbours are strong baselines on TESSERA. Gradient boosting and small neural networks sometimes add a few points.
- **Spatial cross-validation.** Neighbouring pixels are nearly identical. If training and test points come from the same area, accuracy is inflated. Group points into spatial blocks (e.g. 0.5° cells) and never split a block between train and test.
- **Report per-class metrics**, not just overall accuracy. For the capstone the numbers that matter are corn's **user's accuracy** (of the pixels mapped as corn, how many really are) and **producer's accuracy** (of the real corn, how much was mapped).
- **Label efficiency**: plot accuracy against the number of training labels. TESSERA's advantage is greatest when labels are few.

### Hands-on

**Step 1. Get embeddings for your labels.**

```python
import sys
sys.path.insert(0, "capstone")
import geopandas as gpd
import numpy as np
from tcorn import embed, model

train = gpd.read_file("data/labels/m06_training.gpkg").dropna(subset=["ref_class"])
df = embed.sample(train, 2024, "outputs/m07/train_emb.parquet")
X = embed.matrix(df)
ok = np.isfinite(X).all(1)
df, X = df[ok], X[ok]
y = df["ref_class"].astype(int).to_numpy()
groups = model.spatial_blocks(df.lon.values, df.lat.values, block_deg=0.05)  # small box: small blocks
```

In the learning box, blocks of 0.05° (about 5 km) make sense. In the capstone use 0.5°.

**Step 2. Compare models.**

```python
table = model.compare(X, y, groups)
print(table)
table.to_csv("outputs/m07/model_comparison.csv", index=False)

best = model.spatial_cv(X, y, groups, "logreg")
print(best["confusion"])
print(best["report"])
```

**Step 3. Random vs spatial CV.** Run the same models with ordinary random 5-fold CV (`sklearn.model_selection.cross_val_score` with `KFold(shuffle=True)`). Write down how much higher random CV is. That gap is the optimism you avoid.

**Step 4. Learning curve.**

```python
from sklearn.model_selection import GroupShuffleSplit
sizes = [25, 50, 100, 200, 400, len(y)]
for n in sizes:
    scores = []
    for seed in range(5):
        rng = np.random.default_rng(seed)
        idx = rng.choice(len(y), size=min(n, len(y)), replace=False)
        r = model.spatial_cv(X[idx], y[idx], groups[idx], "logreg", n_splits=3)
        scores.append(r["macro_f1"])
    print(n, round(np.mean(scores), 3))
```

**Step 5. TESSERA vs NDVI-only.** Compute the three NDVI features from Module 5 for the same points and train the same models on them. Compare macro-F1. Then try TESSERA + NDVI features together.

**Step 6. Validate on the reference sample.** Train on all training labels, predict the 300 reference points, and compute the confusion matrix. This is your first honest accuracy figure.

### Exercises

1. Which pairs of classes are most confused? Look at 10 of the misclassified points' NDVI curves. Are they model errors or label errors?
2. Try merging classes 2 and 3 and then 1+2+3 ("any second crop"). How does accuracy change? What does that tell you about where the difficulty is?
3. Calibrate probabilities (`sklearn.calibration.CalibratedClassifierCV`) and plot a reliability diagram. Calibrated probabilities matter if you later want soft area estimates.
4. Smooth a predicted map from your Module 4 box with a 3 × 3 majority filter (`scipy.ndimage`). Does visual quality improve? Does reference accuracy change?

### Checkpoint

- [ ] `model_comparison.csv` with spatial CV results for at least 4 models.
- [ ] The random-vs-spatial CV gap, written down.
- [ ] A learning curve and an honest reference-sample confusion matrix.
- [ ] You can name the class pair that limits accuracy, and why.

---

## Module 8 — Time: transfer across years

**Goal:** learn what happens when a model trained on one year is applied to another, and how to use more than one year.

**Time:** 4 hours.

### Ideas you need

- Each year's embeddings are computed independently. A corn field in 2023 and one in 2024 should land in similar places in the embedding space, but weather, sowing dates and sensor availability shift things.
- The capstone year may not be the year where you have the most labels. Knowing how much accuracy you lose when you transfer is part of the job.
- Labels are per year: a field that was soy→corn in 2023 may be soy→cotton in 2024. Never copy labels across years without checking.

### Hands-on

**Step 1.** Pick 150 of your training points and label them also for 2023 (Module 5 NDVI with the window shifted by one year).

**Step 2. Year-to-year matrix.** Train on 2023, test on 2024; train on 2024, test on 2023; and within-year with spatial CV. Fill this table:

| Trained on ↓ / Tested on → | 2023 | 2024 |
|---|---|---|
| 2023 | (spatial CV) | |
| 2024 | | (spatial CV) |

**Step 3. Pooling years.** Train on 2023 + 2024 labels together (each with its own year's embedding) and test on each year. Pooling usually helps.

**Step 4. Stacking years.** Concatenate the embeddings of Y-1 and Y for each point (256 features). Does knowing last year's sequence help predict this year's second crop? (In rotation systems it can.)

### Exercises

1. Map the cosine similarity between 2023 and 2024 embeddings for your Module 4 box. Bright = stable, dark = changed. Check five dark fields with NDVI: what changed?
2. If you had labels only for 2023, how would you get a 2024 map with the least labelling effort? Write a short plan (hint: transfer, then active learning on 2024).

### Checkpoint

- [ ] The year-to-year table filled in.
- [ ] A one-paragraph conclusion: how many new labels you would need per new year.

---

## Module 9 — Scaling up: streaming, tiling, parallel work

**Goal:** turn a model into a map for a large area without running out of memory, disk or patience. This is also where you run the capstone package for the first time.

**Time:** 4 hours.

### Ideas you need

- **Tile the problem.** The capstone package cuts the state into 0.1° tiles (about 11 × 11 km). Each tile is read with `read_region_quantized`, classified in strips of 256 rows, and written as a small 2-band GeoTIFF: band 1 = class, band 2 = probability of corn × 250. The embeddings are never stored, only the result, which is about 1/100 of the size.
- **Exactly-once pixels.** Each tile only keeps pixels whose centre falls inside the tile box *and* inside the state boundary. So no pixel is counted twice at tile edges and nothing outside the state is counted.
- **Resumable.** A tile is written under a temporary name and renamed only when complete. Rerunning skips finished tiles.
- **Bandwidth is the real limit.** A 0.1° tile is about 150 MB of int8 data. Mato Grosso has around 7,500 such tiles, so a full-state run downloads about 1.1 TB. At 100 Mbit/s that is about 25 hours of transfer. With 4 parallel workers and enough bandwidth, a single tile takes about 6 s, so compute is rarely the bottleneck.
- **Skip what you don't need.** Tiles with no cropland (from MapBiomas or your own non-crop mask) can be skipped or classified as non-crop, cutting the work by half or more.

### Hands-on

**Step 1. Get a boundary.** For practice, use a municipality, e.g. Lucas do Rio Verde (IBGE code 5105259) (not run here):

```python
import geobr
mun = geobr.read_municipality(code_muni=5105259, year=2022)
mun.to_file("data/boundaries/lucas.gpkg")
```

**Step 2. Make tiles and look at them.**

```python
import sys
sys.path.insert(0, "capstone")
from tcorn import aoi
b = aoi.load_boundary("data/boundaries/lucas.gpkg")
tiles = aoi.make_tiles(b, 0.1)
print(len(tiles), tiles.utm_zone.value_counts())
tiles.to_file("outputs/m09/tiles.gpkg")
```

Open `tiles.gpkg` in QGIS over the boundary.

**Step 3. Run the map for 25 tiles** with the model you saved in Module 7 (`joblib.dump(m, "outputs/m07/model.joblib")`):

```python
from tcorn import mapping
mapping.run(tiles.head(25), b, 2024, "outputs/m07/model.joblib",
            "outputs/m09/map", target_class=1, n_workers=4)
```

Time it. Kill it halfway (Ctrl+C) and rerun: it should skip the finished tiles.

**Step 4. Mosaic for viewing.**

```bash
gdalbuildvrt outputs/m09/map_utm21.vrt outputs/m09/map/utm21/*.tif
```

Open the VRT in QGIS, style band 1 with a palette. Check a few fields against imagery.

**Step 5. Count pixels.**

```python
from tcorn import area
print(area.count_pixels("outputs/m09/map"))
```

Compare the total mapped hectares with the municipality's official area (IBGE). They should be close; if not, find out why before the capstone.

### Exercises

1. Run with 1, 2, 4 and 8 workers. Plot tiles per minute. Where does it stop improving, and is that your CPU or your connection?
2. Estimate the time and data volume for the whole state from your measured rate.
3. Add a tile filter: skip tiles whose MapBiomas agriculture share is below 2%. How many tiles does that remove in your test area?

### Checkpoint

- [ ] A resumable map of at least 25 tiles, viewed in QGIS.
- [ ] Mapped area ≈ official area for your test municipality.
- [ ] A written time and data budget for the full state.
- [ ] Any bug you found in the capstone package, fixed and noted in your notebook.

---

## Module 10 — From map to hectares: area estimation

**Goal:** produce an area figure with a confidence interval that a statistician would accept, and compare it with official statistics.

**Time:** 6 hours.

### Ideas you need

- **Pixel counting is biased.** If corn is over-mapped in some places and under-mapped in others, the errors don't cancel. A map with 90% accuracy can still be 15% off in area. You saw in Module 4 how much a threshold moves the area.
- **The fix (Olofsson et al. 2014)**: treat the map classes as strata. Inside each stratum, the reference sample tells you what share is really corn. Area of corn = Σ over strata (stratum area share × share of reference points in that stratum that are really corn) × total area. The same formulas give a standard error.
- **Stratified reference sampling.** Since corn is a minority, put more reference points in the "mapped corn" stratum than its area share would give it. A common design: at least 75–100 points per stratum, the rest in proportion to area.
- **Two routes to the same estimator:**

| | Route A: sample-based | Route B: map-based |
|---|---|---|
| Stratum weights from | Model predictions on a large random sample (e.g. 100,000 points) | Pixel counts of the full map |
| TESSERA data needed | About 100,000 points × 128 bytes ≈ 13 MB. **About 20 minutes** at 100 points/s | Whole state, about 1.1 TB |
| What you get | Area + CI at state level (and big regions) | Area + CI **and** a map, municipal totals, maps for other uses |
| When to use | First estimate, quick reruns, other states, other years | Final product |

Route A works because with a large simple random sample, the share of points in each predicted class is an excellent estimate of the stratum weight. Its sampling error is small next to the reference-sample error.

- **What the official numbers measure:**

| Source | Measures | For safrinha year Y |
|---|---|---|
| IBGE PAM | Harvested area (and planted), annual, by municipality, released about 9 months later | "Milho 2ª safra", year Y |
| IBGE LSPA | Monthly forecasts of the same | year Y |
| CONAB | Planted area by state, monthly surveys during the season | crop year (Y-1)/Y, "milho 2ª safra" |
| IMEA | Planted area by Mato Grosso region, frequent reports | crop year (Y-1)/Y |

Expect differences of several percent between these sources themselves. Your estimate is good if its confidence interval overlaps the range of official numbers, and if the municipal pattern matches.

### Hands-on

**Step 1. Do the estimator by hand once.** Suppose a map of a 1,000,000 ha region gives: corn 120,000 ha, other 880,000 ha. You check 100 reference points in "mapped corn" (88 really corn) and 200 in "mapped other" (6 really corn). Compute by hand:

- W_corn = 0.12, W_other = 0.88
- corn share = 0.12 × 0.88 + 0.88 × 0.03 = 0.1056 + 0.0264 = 0.132 → **132,000 ha** (pixel counting said 120,000)
- Now verify with the package:

```python
import sys
sys.path.insert(0, "capstone")
import pandas as pd
from tcorn import area

ref = pd.DataFrame({
    "map_class": [1] * 100 + [5] * 200,
    "ref_class": [1] * 88 + [5] * 12 + [1] * 6 + [5] * 194,
})
print(area.stratified_estimate({1: 0.12, 5: 0.88}, ref, total_ha=1_000_000, target=1))
```

Read the result: area, 95% CI, user's and producer's accuracy.

**Step 2. Route B on your Module 9 municipality.** Weights from `area.count_pixels(...)`; reference points from a stratified random sample drawn *inside the map strata* (draw random points, read the map class at each, keep 75 per stratum). Label them (Module 6 protocol) and estimate.

**Step 3. Route A on the same municipality.**

```python
from tcorn import aoi, embed
import joblib, numpy as np
b = aoi.load_boundary("data/boundaries/lucas.gpkg")
big = aoi.random_points(b, 20_000, seed=7)
dfb = embed.sample(big, 2024, "outputs/m10/big_sample.parquet")
Xb = embed.matrix(dfb); ok = np.isfinite(Xb).all(1)
m = joblib.load("outputs/m07/model.joblib")
pred = m.predict(Xb[ok])
W = pd.Series(pred).value_counts(normalize=True).to_dict()
print(W)
```

Use these weights with the same reference sample. Compare Route A and Route B.

**Step 4. Compare with IBGE** (not run here). The SIDRA API serves PAM. Table 839 holds corn by 1st and 2nd harvest. **Check the variable and category codes first**, they are part of the exercise:

```python
import requests
print(requests.get("https://apisidra.ibge.gov.br/desctabapi.aspx?c=839").text[:3000])
```

Then query, for example, Mato Grosso (state code 51) for the years you need:

```python
from tcorn.benchmark import sidra
df = sidra(839, "n3", "51", "allxp", "2023,2024", "/c81/allxt")
print(df)
```

and municipalities with level `n6`, code `in n3 51`.

### Exercises

1. In Step 1, change the "mapped other" errors from 6/200 to 12/200. How much does the area move? How much does the CI widen? What does that tell you about where reference effort matters most?
2. How many reference points in "mapped other" would you need to bring the CI to ±5%? Try values by simulation.
3. Compare your municipality's estimate with IBGE PAM harvested area. Write down three reasons they could differ.

### Checkpoint

- [ ] You computed the stratified estimator by hand and it matches the package.
- [ ] Route A and Route B estimates with CIs for one municipality.
- [ ] A comparison with IBGE and a written explanation of the difference.

---

## Module 11 — Going further (optional)

Pick what interests you after the capstone.

**11a. Patches and spatial models.** `read_patch(lon, lat, year, size_px=256)` gives fixed-size chips. Train a small U-Net that takes 128-channel embedding chips and outputs class maps. Spatial context can clean field edges and help separate corn from cotton by field shape and size. Compare against your pixel classifier on the same reference sample.

**11b. Run TESSERA yourself.** The `ucam-eo/tessera` repository has the full pipeline: download and stack Sentinel-1/2 (`tessera_preprocessing/`), then run v1.1 or v2 inference (`tessera_infer_v2/`, Medium model recommended). Requirements are serious: Linux, about 128 GB RAM, at least 1 TB of disk for a 100 × 100 km area, and about 10 hours per 110 km tile on a 128-core CPU plus one GPU. Do this only if you need v2 embeddings for a small area, or a non-calendar year window (for example September to August, aligned with the crop year: an interesting experiment for safrinha).

**11c. v2 Matryoshka.** When v2 embeddings for Brazil appear in the store (`GeoTesseraZarr("v2")` or a specific variant such as `"v2-2B-L~beta2"`; check `geotessera info`), redo the capstone at `depth=16` and `depth=128` with `sample_points(..., depth=16)`. Compare accuracy and cost. A 2026 paper (arXiv 2611.32329) proposes lightweight translation between TESSERA versions, which could let you reuse v1.1-trained models on v2.

**11d. Web maps.** `geotessera webmap pca.tif --output map/ --serve` makes a browsable map. Useful for sharing results.

**11e. Field-level statistics.** Segment fields (from imagery or from embedding edges), then classify per field by averaging embeddings. Usually more stable and more useful for agronomy.

---
## Capstone — Safrinha corn area in Mato Grosso

**Question:** how many hectares of second-season (safrinha) corn were grown in Mato Grosso in year Y, with what uncertainty, and how does that compare with IBGE, CONAB and IMEA?

**Time:** 30–50 hours, most of it labelling.

**Built to be rerun.** Everything specific to the state and year lives in one config file. A rerun for Paraná 2025 means a new config, new labels, and the same code (see C9).

### C0. Decide the year

TESSERA v1.1 covers 2017–2025, and you confirmed all nine years are available in Mato Grosso in Module 0. Choose with these criteria:

| Criterion | Why it matters |
|---|---|
| Official statistics are final | IBGE PAM for year Y is released around September of Y+1; CONAB and IMEA close the crop year (Y-1)/Y during the second half of Y |
| You can label it | Sentinel-2 coverage is good from 2018 onwards; Google Earth historical imagery varies |
| It is a "normal" year, or deliberately not | A drought or late-soy year makes the problem harder, which is useful in a second run but not in the first |

**Recommendation: start with 2024.** All benchmarks are final, and you can then rerun 2025 as a transfer test (Module 8 at state scale). Write your choice and reasons in `notebook.md`.

### C1. Configure the run

```bash
cd ~/learning/tessera/capstone
cp config.example.yaml configs/MT_2024.yaml   # edit year, paths
```

Get the boundary (not run here):

```python
import geobr
mt = geobr.read_state(code_state="MT", year=2020)
mt.to_file("data/boundaries/MT.gpkg")
```

Make the tiles and record the numbers in your notebook:

```python
import sys; sys.path.insert(0, ".")
from tcorn import config, aoi
cfg = config.load("configs/MT_2024.yaml")
b = aoi.load_boundary(cfg.boundary_file)
tiles = aoi.make_tiles(b, cfg.tile_deg)
tiles.to_file(cfg.root / "tiles.gpkg")
print(len(tiles), tiles.utm_zone.value_counts().to_dict())
STATE_HA = b.to_crs("EPSG:5880").area.iloc[0] / 1e4   # SIRGAS 2000 / Brazil Polyconic
print("state area, ha:", STATE_HA)
```

Run C1 to C5 in one Jupyter session (`notebooks/capstone.ipynb`) so `cfg`, `b`, `m` and `STATE_HA` stay defined.

Use one equal-area or near-equal-area projection for the state's total area and keep it in the config notes. You will need `total_ha` for the estimator.

### C2. Training labels across the whole state

Mato Grosso is not uniform. IMEA divides it into seven macro-regions (Noroeste, Norte, Nordeste, Médio-Norte, Oeste, Centro-Sul, Sudeste). Corn dominates in the Médio-Norte; cotton is strong in the Oeste (Sapezal, Campo Novo do Parecis) and Sudeste (Primavera do Leste, Campo Verde); the north has more pasture and forest.

1. Target **1,000–1,500 training points**, with every macro-region represented and at least 150 points each of classes 1, 2 and 3.
2. Use the Module 6 workflow: clusters → active learning → targeted manual labels in cotton areas.
3. Same legend, same protocol. Save to `data/labels/MT_2024_training.gpkg`.
4. Keep a log: hours spent, points per hour, unsure points.

### C3. Train and choose the model

```python
from tcorn import embed, model
import geopandas as gpd, numpy as np, joblib
tr = gpd.read_file("data/labels/MT_2024_training.gpkg").dropna(subset=["ref_class"])
df = embed.sample(tr, cfg.year, cfg.root / "train_emb.parquet")
X = embed.matrix(df); ok = np.isfinite(X).all(1); df, X = df[ok], X[ok]
y = df.ref_class.astype(int).to_numpy()
g = model.spatial_blocks(df.lon.values, df.lat.values, block_deg=0.5)
print(model.compare(X, y, g))
m = model.fit(X, y, "logreg")            # or whichever won
joblib.dump(m, cfg.root / "model.joblib")
```

Record the spatial-CV confusion matrix. **Don't touch the reference sample at this stage.**

### C4. Route A: big random sample and stratum weights

```python
from tcorn import aoi, embed
import pandas as pd
big = aoi.random_points(b, 100_000, seed=2024)
dfb = embed.sample(big, cfg.year, cfg.root / "big_sample.parquet", chunk=5000)   # ~20 min, resumable
Xb = embed.matrix(dfb); okb = np.isfinite(Xb).all(1)
dfb["pred"] = 5                            # water / no-data points count as non-crop
dfb.loc[okb, "pred"] = m.predict(Xb[okb])
W = dfb.pred.value_counts(normalize=True).sort_index().to_dict()
print(W)                                   # e.g. {1: 0.0x, 2: ..., 5: 0.7x}
dfb.drop(columns=embed.EMB_COLS).to_parquet(cfg.root / "big_sample_pred.parquet")
```

Points that fall on water come back NaN. They are kept and counted as class 5, so the weights still describe the whole state. Note their share in your notebook.

**First answer, uncorrected:** `W[1] × total_ha`. Write it down. It is the equivalent of pixel counting.

### C5. Reference sample and bias-corrected area

Draw the reference sample **from the big sample**, stratified by predicted class:

| Stratum (predicted class) | Reference points |
|---|---|
| 1 Safrinha corn | 150 |
| 2 Second-season cotton | 100 |
| 3 Other second crop | 100 |
| 4 Single crop / fallow | 100 |
| 5 Non-crop | 150 |

```python
ref = (dfb.groupby("pred", group_keys=False)
          .apply(lambda d: d.sample(n={1: 150, 2: 100, 3: 100, 4: 100, 5: 150}[d.name], random_state=1)))
ref = gpd.GeoDataFrame(ref, geometry=gpd.points_from_xy(ref.lon, ref.lat), crs=4326)
ref = ref.rename(columns={"pred": "map_class"})
ref["ref_class"] = None
ref[["point_id", "map_class", "ref_class", "geometry"]].to_file("data/labels/MT_2024_reference.gpkg")
```

**Label the reference points blind**: hide the `map_class` column while you label. Check none is within 500 m of a training point (drop and redraw those that are).

Then:

```python
from tcorn import area
ref = gpd.read_file("data/labels/MT_2024_reference.gpkg").dropna(subset=["ref_class"])
ref["ref_class"] = ref.ref_class.astype(int)
res = area.stratified_estimate(W, ref, total_ha=STATE_HA, target=1)
print(res)
```

You now have the **Route A estimate**: safrinha corn area with a 95% CI, and corn user's and producer's accuracies. This is already a complete capstone result.

### C6. Route B: the wall-to-wall map

Only start this when Route A is done and you have checked the time and data budget from Module 9.

1. Optional but recommended: drop tiles with no cropland (MapBiomas agriculture share < 2%). Treat their area as class 5.
2. Run `mapping.run(tiles, b, cfg.year, cfg.root / "model.joblib", cfg.root / "map", n_workers=cfg.n_workers)`. Expect 1+ day for the full state on a home connection. It resumes after interruptions.
3. Build one VRT per UTM zone and inspect in QGIS at several places.
4. `area.count_pixels(cfg.root / "map")` gives map-based weights. Reuse **the same reference sample** (the model and pixels are the same, so each reference point's predicted class is its map class; verify on 20 points) and run `stratified_estimate` with the map weights.
5. Municipal totals: zonal statistics of class 1 per municipality (rasterstats or `exactextract` on the VRTs, using `geobr.read_municipality(code_muni="MT")`).

### C7. Compare with official statistics

Build this table:

| Source | Measure | Year/crop year | Area (ha) |
|---|---|---|---|
| Your Route A | Bias-corrected, 95% CI | Y | |
| Your Route B | Bias-corrected, 95% CI | Y | |
| Your pixel count | Uncorrected | Y | |
| IBGE PAM | Harvested (and planted) area, milho 2ª safra | Y | |
| CONAB | Planted area, milho 2ª safra, final survey | (Y-1)/Y | |
| IMEA | Planted area, final | (Y-1)/Y | |

And, for Route B, a scatter plot of your municipal corn area against IBGE PAM municipal area (log-log), with the 1:1 line. Look at the five municipalities furthest from the line.

### C8. Write it up

`capstone/REPORT_MT_2024.md`, about 5 pages:

1. Question, area and year
2. Data: TESSERA version and library version, labels (how many, how made, protocol), official statistics
3. Method: legend, model, spatial CV, sampling design, estimator
4. Results: accuracy table, area with CI (Route A and B), comparison table, map figure, municipal scatter
5. Error sources: corn vs cotton confusion, label quality, calendar effects (late corn harvested after the window, early sowing), what official numbers measure
6. What you would change for the next state or year
7. Reproducibility: config file, commands, run times, data volumes

### C9. Rerunning for another state or year

| Step | Same code | What changes |
|---|---|---|
| Config | ✓ | `state_uf`, `state_ibge_code`, `year`, `boundary_file`, `workdir` |
| Calendar check | | Redo Module 5 for the new state. Paraná and Mato Grosso do Sul sow safrinha later and risk frost; Goiás is close to Mato Grosso; MATOPIBA states have a different rain calendar |
| Legend | ✓ mostly | Drop cotton where it is negligible; add classes if needed (e.g. wheat in Paraná's winter) |
| Training labels | | Need new labels; your MT model is a starting point for active learning, not a final model |
| Reference sample | | **Always new and random.** Never reuse another state's |
| Route A | ✓ | About 20 minutes of TESSERA reads per 100,000 points |
| Route B | ✓ | Budget with Module 2's function first |
| Benchmarks | ✓ | Same SIDRA query with the new state code; CONAB has all states; IMEA is Mato Grosso only (look for the state's equivalent, e.g. DERAL in Paraná) |

### Success criteria

| Level | You have |
|---|---|
| **Pass** | Route A estimate with CI, reference sample ≥ 500 labelled blind, comparison with IBGE and CONAB, report written |
| **Good** | Plus Route B map for the state, municipal comparison, corn user's and producer's accuracy ≥ 85% |
| **Excellent** | Plus a second year (transfer test) or a second state run from the same code, and a written analysis of the corn–cotton confusion |

---

## Appendix A — geotessera 0.11.1 cheat sheet

```python
from geotessera import GeoTesseraZarr
gt = GeoTesseraZarr()                     # v1.1 store; GeoTesseraZarr(cache_dir="...") to persist reads
gt.years                                  # [2017, ..., 2025]
vec, status = gt.probe(lon, lat, year)    # status: valid | water | nodata | outside
X = gt.sample_points([(lon, lat), ...], year)              # (N,128) float32, NaN rows = no data
emb, tr, crs = gt.read_region((w, s, e, n), year)          # (H,W,128) float32, native UTM
q, scales, tr, crs = gt.read_region_quantized(bbox, year)  # int8 + per-pixel scale, 1/4 memory
for block, tr, crs in gt.iter_region(bbox, year, strip_rows=512): ...
patch, tr, crs = gt.read_patch(lon, lat, year, size_px=256)  # merges UTM zones
files = gt.export_geotiffs(bbox, year, "out/", bands=[0, 1, 2])  # one file per zone
gt.export_geotiffs(bbox, year, "out/", dry_run=True)       # size estimate only
ds = gt.open_zone(lon=-55.7)              # xarray Dataset with .tessera accessor
# v2 stores only (when published): depth=16|32|64 on sample_points / read_region / export_geotiffs
```

CLI: `geotessera info`, `coverage --country Brazil --year 2024`, `download --bbox 'w,s,e,n' --year 2024`, `visualize in/ out.tif`, `webmap rgb.tif --output map/ --serve`.

## Appendix B — Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| All NaN for a point | Water, or lat/lon swapped | Use `probe`; check (lon, lat) order |
| Half of a region empty | Bbox crosses a UTM seam (54°W, 60°W) | Use 0.1° tiles, `read_patch`, or `export_geotiffs` |
| `ValueError: depth 16 not in this store` | Matryoshka depths exist only in v2 stores | Use full 128 on v1.1 |
| Method not found | Different geotessera version | `pip show geotessera`; this path uses 0.11.1 |
| Very slow point sampling | Points spread over many chunks | Sort points by location, sample in chunks, run overnight; it resumes |
| NDVI values strange from 2022 on | Sentinel-2 +1000 offset | Subtract 1000 for scenes from 25 Jan 2022 |
| Accuracy great in CV, poor on reference | Random CV, or training points near reference points | Spatial CV; 500 m buffer between samples |
| Area very different from IBGE | Pixel counting, or different measure (planted vs harvested) | Use the stratified estimator; read Module 10's source table |

## Appendix C — Sources

- TESSERA v1 paper: arXiv 2506.20380 (latest version November 2025)
- TESSERA v2 paper, "Scaling Pixel-wise Earth Foundation Models": arXiv 2607.03949 (August 2026)
- Model and inference code: github.com/ucam-eo/tessera · Library: github.com/ucam-eo/geotessera · Docs: geotessera.readthedocs.io · PyPI: pypi.org/project/geotessera (0.11.1, 20 Nov 2026)
- Hugging Face collection: huggingface.co/geotessera (v1.0, v1.1, v2 Nano/Small/Medium/Large, 2B teacher)
- Cross-version translation of TESSERA embeddings: arXiv 2611.32329
- Simoes et al. 2020, Land use and cover maps for Mato Grosso State 2001–2017, Scientific Data 7:34
- Olofsson et al. 2014, Good practices for estimating area and assessing accuracy of land change, Remote Sensing of Environment 148
- IBGE SIDRA (PAM, LSPA) · CONAB Boletim da Safra de Grãos · IMEA boletins
- Companion review: [AI for Crop Classification and Crop Area Estimation (version 2)](https://claude.ai/artifact/E8bvtXnM3t67urrgNkxDDL)
