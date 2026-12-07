# AI for Crop Classification and Crop Area Estimation: A Practitioner's Review (version 2)

Dec 3, 2026 · @Wasdal

Version 2. It keeps the structure and approach of [version 1](https://claude.ai/artifact/EH4u6EyzFVcNBAgGgS7fvR), which stays unchanged, and adds facts checked in December 2026.

## Executive summary

In late 2026, the fastest credible route to a crop map is a lightweight classifier on top of precomputed satellite embeddings, trained on a few thousand well-sampled field labels. That map is not the final product, though. The area figure has to come from a probability sample of reference data, not from counting pixels.

What changed in 2024–2026:

- **Analysis-ready embedding fields.** Google's [Satellite Embedding dataset](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL) (AlphaEarth Foundations, or AEF) gives every 10 m pixel a 64-dimensional vector summarising a year of multi-sensor observations, from 2017. [TESSERA](https://arxiv.org/html/2506.20380v6) is the open alternative: 128 dimensions, Sentinel-1/2 only, with open weights, code and global embeddings for 2017–2025, streamed through the [geotessera](https://pypi.org/project/geotessera/) library.
- **A second generation of open pixel models.** [TESSERA v2](https://huggingface.co/papers/2607.03949.md) (2026) distils a 1-billion-parameter teacher into students from 1M to 44M parameters, with embeddings you can truncate to 16, 32, 64 or 128 dimensions. Its global embeddings are announced but not yet released.
- **Pretrained encoders you fine-tune.** Presto (pixel time series, used operationally in ESA WorldCereal), [Prithvi-EO-2.0](https://arxiv.org/abs/2412.02732) (spatio-temporal ViT on HLS 30 m), [OlmoEarth](https://allenai.org/blog/olmoearth-models) (Ai2, November 2025), plus SatMAE, CROMA, AnySat, Galileo and others.
- **A global field-boundary layer.** [Fields of The World](https://arxiv.org/abs/2605.11055) released the first open global 10 m field-boundary map for 2024–2025, which makes per-field classification possible almost anywhere.

What has not changed:

- Labels and sampling decide accuracy more than the choice of model does.
- Geographic and inter-annual transfer is still the weak point. Several 2026 benchmarks show foundation models lose much of their advantage in a new region.
- Embeddings are not automatically better: in some crop tasks, good handcrafted features match or beat them ([Lisaius et al.](https://arxiv.org/html/2601.16900v1)).
- Area statistics need design-based estimation: a stratified sample, an error matrix in area proportions, and confidence intervals ([Olofsson et al. 2014](https://doi.org/10.1016/j.rse.2014.02.015); [CEOS LPV protocol v1.1, 2025](https://lpvs.gsfc.nasa.gov/PDF/CEOS_WGCV_LPV_Land_Cover_protocol_Nov2025_V1.1.pdf)).

## How to read this review

The Background section explains how crop mapping was done before AI. Sections 1–3 cover the basics: what to produce, which satellite data to use, and how phenology and multi-cropping shape the problem. Section 4 surveys model families; sections 5 and 5b explain embeddings and foundation models, with TESSERA in depth. Sections 6–8 cover labels, testing and area statistics, where most projects succeed or fail. Sections 9–13 deal with field boundaries, tooling, an in-house pipeline, the roadmap and common mistakes. Technical terms are explained where they first appear and again in the Glossary.

Where useful, a section closes with an **Example** drawn from Brazil's soy and second-season corn double-cropping system, a demanding case that exercises most of the issues covered.

## Background: how it was done before AI and embeddings

For most of the 20th century, crop areas came from people, not satellites: farmer interviews, agricultural censuses and field surveys. From the 1970s, satellite images were added, first interpreted by eye and then classified with statistical rules. Machine learning became standard in the 2000s–2010s, deep learning around 2017, and embeddings from 2024. Each step added to the earlier ones rather than replacing them, and the sampling methods of the survey era are still how area is estimated correctly today.

| Period | Main data | How crops were mapped | How area was estimated |
| --- | --- | --- | --- |
| Before the 1970s | Censuses, farmer questionnaires, extension-agent reports, aerial photographs | Hand-drawn maps from field visits and aerial photo interpretation | Census totals and sample surveys. Area-frame surveys divide the land into segments, randomly select some, and visit them (e.g. the USDA June survey). Subjective estimates by local informants were common and still feed some official statistics, such as parts of IBGE's monthly crop survey (LSPA) in Brazil. |
| 1970s–1980s | Landsat (from 1972), printed images and early digital data | Visual interpretation by trained analysts. Early digital classification: unsupervised clustering (ISODATA, k-means), where the computer groups similar pixels and an analyst names each group; supervised maximum-likelihood classification, where each pixel goes to the statistically most likely class | NASA/USDA/NOAA's LACIE (1974–77, wheat) and AgRISTARS (1980–86) combined satellite classifications with ground samples. Regression estimators used the satellite map as an auxiliary variable to reduce survey error. |
| 1990s–2000s | Landsat TM/ETM+, SPOT, MODIS (250 m, daily, from 2000) | Vegetation-index (NDVI) time series to follow phenology; rule-based thresholds ("soy if NDVI peaks in January and drops by March") and decision trees. The USDA Cropland Data Layer started in 1997. In Brazil, INPE's Canasat (from 2003) mapped sugarcane by visual interpretation of Landsat. | The EU's MARS project (from 1988) and national agencies used area-frame samples with satellite maps in regression or calibration estimators. Pixel counting was used too, but known to be biased. |
| 2010s | Free Landsat archive (2008), Sentinel-1 and -2 (2014–2017), Google Earth Engine | Random Forest, SVM and gradient boosting on multi-date composites, indices and phenometrics. National and continental maps became routine. MapBiomas (Brazil) began annual Landsat land-use maps back to 1985. | Good-practice guidance formalised stratified sampling with the map as strata (Olofsson et al. 2014). |
| From about 2017 | Dense Sentinel time series, large label sets (e.g. EU parcel declarations) | Deep learning: LSTMs, temporal CNNs, then attention models (PSE-TAE, U-TAE) that learn features from the time series instead of analysts designing them | Same design-based methods; maps became better strata. |
| From 2023–2024 | Foundation models; precomputed embeddings (AlphaEarth, TESSERA) | Embeddings plus light heads, and fine-tuning of foundation models with few labels (sections 5 and 5b) | Unchanged in principle: the map stratifies, the reference sample estimates. |

What carries over from the older methods:

- **Phenology is still the key signal.** The rules analysts once wrote by hand are what deep models and embeddings now learn from data.
- **Visual interpretation is still essential**, now mainly for reference data and quality control rather than for producing the map.
- **Area-frame and stratified sampling remain the basis of trustworthy area statistics.** Better maps make sampling more efficient, but do not remove the need for a probability sample.
- **The bottleneck has shifted.** It used to be analyst time and image cost. Now it is good labels and checking that models still work in new regions and years.

## The end-to-end workflow at a glance

A crop-area project runs on two tracks that must stay separate. The modelling track turns training labels into a map. The statistical track uses that map only to stratify an independent reference sample, which then gives the area estimate with a confidence interval.

&#91;embedded content: end-to-end workflow · mapping, then sample-based area estimation\]

Training labels feed the classifier; the reference sample is drawn only after the map is final and never enters training.

## 1. Frame the problem before choosing a model

"Crop classification" covers several different products. Each needs different labels, a different model output and a different way of validating it, so decide which ones the project owes its users before collecting any data.

| Product | Question it answers | Typical output | How it is judged |
| --- | --- | --- | --- |
| Cropland mask | Is this pixel cultivated this season? | Binary raster, 10–30 m | User's and producer's accuracy of the cropland class |
| Crop type map | Which crop is grown here? | Multi-class raster or per-field labels | Per-class F1, confusion matrix, macro metrics |
| Crop area estimate | How many hectares of a crop are in region X? | A number with a confidence interval, per admin unit | Standard error and bias from a probability sample |
| Field boundaries | Where does one field end and the next begin? | Polygons | Object F1, IoU, over- and under-segmentation |
| Early-season / in-season map | What is being planted, before harvest? | Map updated every 1–2 weeks | Accuracy as a function of the date of the last observation |

Things to pin down up front:

- **Legend.** Which classes, at what level of detail? Make it hierarchical (cropland → cereals → winter wheat). Include an explicit "other crop" class, and "other land" if you are not using a mask. Merge classes that cannot be told apart spectrally, such as durum versus bread wheat.
- **Season definition.** Calendar year, agricultural year or a specific season? Double cropping means one pixel can hold two crops in one year, and annual embeddings summarise both in a single vector (section 3).
- **Class rules.** Write down edge cases before anyone labels: intercropping, silage versus grain, failed or replanted fields, cover crops, "planted" versus "harvested" area.
- **Minimum mapping unit and resolution.** The minimum mapping unit is the smallest area the map promises to get right. Smallholder fields under 0.5 ha need 3–5 m imagery or careful handling of mixed pixels (pixels straddling a field edge). Large mechanised fields work fine at 10–30 m.
- **Latency.** End-of-season maps can use the full year's time series. In-season maps need models trained on truncated time series, which rules out annual embedding products.
- **Required precision.** For example, "crop area per municipality within ±5% at 95% confidence." This sets the size of your reference sample, not of your training set.
- **Benchmarks.** Which official statistics will users compare you with, at what spatial level and release date? In Brazil, for instance, IBGE's PAM reports first- and second-season corn separately by municipality.

## 2. Raster data: sensors, preprocessing and time series

Crops are recognised by how they change over a season, not by a single image. The core input is therefore a dense, cloud-robust time series, and optical and radar data complement each other. If you work from precomputed embeddings, most of the preprocessing below has already been done for you, but you still need to know what was done.

| Source | Resolution / revisit | Strength for crops | Watch out for |
| --- | --- | --- | --- |
| Sentinel-2 MSI (L2A) | 10 m (visible, NIR), 20 m (red-edge, SWIR); \~5 days | Red-edge and SWIR bands separate crop types well | Clouds; persistent gaps in tropical rainy seasons |
| Sentinel-1 SAR (C-band) | \~10 m; 6–12 days | Works through cloud; sensitive to structure and moisture (rice flooding, canopy growth, harvest) | Speckle; only one satellite between the S1B failure (Dec 2021) and S1C (launched Dec 2024); terrain and soil-moisture effects |
| Landsat 8/9 and HLS | 30 m; 2–3 days combined with S2 | Archive back to the 1980s for historical baselines; HLS is the input to Prithvi | Coarser for small fields |
| PlanetScope | \~3 m; near-daily | Smallholder fields, field boundaries, early-season detail, visual interpretation of reference points | Commercial licence; cross-sensor radiometric inconsistency |
| MODIS / VIIRS | 250–500 m; daily | Regional crop calendars and phenology | Far too coarse for field-level maps |
| Precomputed embeddings (AEF, TESSERA) | 10 m; annual | No preprocessing; multi-sensor fusion already done | Annual only; fixed representation; licence and versioning |

Terms used in the table and the steps below:

- **Spectral bands.** Optical sensors measure reflected light in several wavelength ranges. Red-edge bands (just beyond visible red) track chlorophyll and canopy development. SWIR (short-wave infrared) responds to water in leaves and soil. Both help separate crops that look alike in visible light.
- **Radar backscatter.** Sentinel-1 sends microwave pulses and measures how much energy returns. VV and VH are polarisations (vertical sent, vertical or horizontal received). VH is especially sensitive to canopy volume, so it rises as a crop grows. Speckle is the grainy noise typical of radar images.
- **Surface reflectance / Level-2A (L2A).** Imagery corrected for atmospheric effects, so values are comparable across dates. HLS (Harmonized Landsat Sentinel-2) is a NASA product that puts Landsat and Sentinel-2 on a common 30 m grid and calibration.
- **Composite.** One image built from several dates, for example the median of all clear observations in a 10-day window. It fills cloud gaps and makes the time series regular.
- **Vegetation indices.** Band ratios such as NDVI (greenness), EVI (greenness, less saturated over dense crops), NDRE (red-edge) and NDWI or LSWI (water content).
- **Harmonic coefficients.** Fitting smooth sine and cosine curves to a pixel's yearly index profile; the coefficients summarise the curve's shape in a few numbers.
- **Phenometrics.** Dates and values describing the season: start of season, peak greenness, end of season, length.

A standard preprocessing chain when working from raw imagery:

1. Use surface reflectance (Sentinel-2 L2A, Landsat Collection 2 Level-2 or HLS). Mask clouds and shadows with a strong mask such as Cloud Score+ (Earth Engine), s2cloudless or Fmask rather than the default QA/SCL band. Expect to lose 50–80% of rainy-season observations in the tropics.
2. Process SAR to calibrated, terrain-corrected backscatter (sigma0 or gamma0; VV, VH and the VH/VV ratio in dB). Apply multi-temporal speckle filtering or temporal averaging.
3. Regularise the irregular time series: 10-day or monthly median composites, followed by linear, harmonic or Whittaker/Savitzky–Golay gap filling. Transformers such as Presto and TESSERA take irregular sequences with masks and day-of-year encodings directly.
4. Add derived features for classical models: indices, harmonic coefficients and phenometrics.
5. Add static context where it helps: elevation, slope and climate. Many foundation models accept these as extra channels.
6. Store results as cloud-optimised GeoTIFF or Zarr datacubes in a single CRS and grid, so features, labels and predictions align pixel for pixel.

Common gotchas: the Sentinel-2 processing-baseline change in January 2022 (a reflectance offset), mixing L1C and L2A, edge-of-swath SAR artefacts, and composite windows that average two different crops.

## 3. Phenology, crop calendars and multi-cropping

Crops are separated far more by **when** they green up, peak and senesce than by how they look on any single date. A single clear image rarely separates maize from sorghum, cotton or a cover crop; a season-long trajectory usually does.

- **Phenology** is the timing of emergence, canopy closure, peak greenness, senescence and harvest. Vegetation indices summarise it; SAR VH tracks biomass and structure.
- **Crop calendars** give the regional window for sowing and harvest. Use them to set feature windows and to align time series between regions (WorldCereal uses season windows for this). Brazil's references are CONAB's crop calendar and the ZARC climate-risk zoning, which sets sowing windows per municipality.
- **Multi-cropping** means one field carries two or more crops per year: rice–wheat in South Asia, winter wheat–summer maize in the North China Plain, soy followed by second-season maize or cotton in Brazil and Paraguay. Centre pivots can carry three.
- **Crop year versus calendar year.** Statistics often use crop years such as 2023/24, while imagery and annual embeddings use calendar dates. Align label definitions with the statistics you will compare against.

### Detecting a second-season crop

Second-season crops are among the harder mapping targets, because several candidates share the same window, the same spectral look and often the same fields.

| Challenge | Why it is hard | What helps |
| --- | --- | --- |
| Competing second crops | Maize, cotton, sorghum, millet, beans, sunflower or wheat can follow the same first crop | Label each as an explicit class; differences in cycle length and senescence date show in full-season profiles and in embeddings |
| Cover crops and forage grasses | Millet or Brachiaria sown for straw green up like a crop | Cover crops usually show lower peak NDVI and no harvest drop; label "first crop → cover/fallow" carefully |
| Intercropping | Maize intercropped with pasture grass keeps the field green after harvest | Define the class rule up front; the crop peak and harvest dip are usually still visible |
| Wide sowing window | Sowing of the second crop depends on when the first was harvested, so profiles shift by weeks | Day-of-year-aware models (TESSERA, transformers) and full-season features handle shifts better than fixed-date composites |
| Cloud cover at sowing | Second crops often establish at the end of a rainy season | Sentinel-1 VH; multi-sensor embeddings |
| Crop failure and drought | Late-sown second crops face the dry season; failed or grazed fields may never peak | Decide whether planted or harvested area is the target |
| Small fields and mixed pixels | Field edges and smallholder plots | 10 m or finer data, per-field pooling, a buffer stratum in the reference sample |
| Annual summaries | One annual vector holds both crops | Fine for classifying the sequence ("soy then maize"); for in-season or per-season maps use a time-series encoder or run TESSERA's pipeline on a custom window |

**Label the sequence, not just the second crop:** soy→maize, soy→cotton, soy→sorghum/millet, soy→cover or fallow, single-season crops, pasture and other land. This gives the classifier a richer target, and you can collapse to binary later.

**Example: second-season (safrinha) maize in Brazil.** Soy is sown September–December and harvested January–April; safrinha maize follows immediately, sown January–March and harvested June–September. Where second-season cotton is grown it is usually the main confuser: it has a longer cycle, stays green into July–August and is defoliated before harvest, while maize senesces around May–June. A calendar-year TESSERA embedding for 2024 holds the early-2024 soy harvest, the whole 2024 safrinha cycle and late-2024 sowing of the next soy crop, which lines up with IBGE's "milho 2ª safra" for 2024 (IBGE assigns a crop to the 1st or 2nd safra by whether most of it is harvested in the first or second half of the year). A 2023 Embrapa-led study using HLS indices with Random Forest, neural networks and XGBoost reached 85–99% overall accuracy mapping the number of cycles and second-season crop types in one Cerrado municipality ([Bolfe et al. 2023](https://www.alice.cnptia.embrapa.br/alice/handle/doc/1155214?locale=en)); transferring that to a whole state is the harder test.

## 4. Model families

There are four families, ordered here from simplest to most data-hungry. Most operational systems combine a strong representation (handcrafted features or embeddings) with a simple classifier; large end-to-end networks are used where dense labels exist.

| Family | Examples | Input | Output | When it wins | Cost |
| --- | --- | --- | --- | --- | --- |
| Classical ML on features | Random Forest, LightGBM/XGBoost, SVM, logistic regression | Per-pixel or per-field feature vectors (composites, indices, harmonics, or embeddings) | One class per pixel or field, plus class probabilities | Few labels (hundreds to a few thousand); fast iteration; runs in Earth Engine; used by MapBiomas and many national maps | Low; CPU |
| Temporal deep learning (pixel or parcel) | 1D-CNN/TempCNN, LSTM/GRU, Transformer, PSE-TAE, L-TAE | Per-pixel or per-parcel time series | Class probabilities per pixel or field; per-date predictions for in-season use | Tens of thousands of labels; strong temporal signal | Moderate; one GPU |
| Spatio-temporal segmentation | U-Net + ConvLSTM, U-TAE, 3D-CNN, TSViT | Image-patch time series (e.g. 128×128×T) | A full label map per patch, optionally field instances; patches stitched wall to wall | Dense wall-to-wall labels such as national parcel registers (PASTIS, EuroCrops) | High; needs dense masks |
| Foundation model + head | Presto, Prithvi-EO-2.0, OlmoEarth, SatMAE, CROMA, AnySat, Galileo, Clay; or precomputed AEF/TESSERA embeddings | Raw time series, or embeddings | Encoder gives embeddings; the head turns them into labels, probabilities, a segmentation map or a continuous value such as yield | Few labels, multi-region work; strong out-of-the-box baselines | From near zero (precomputed) to high (fine-tuning large ViTs) |

What the model names mean:

- **Random Forest** builds hundreds of decision trees on random subsets of the data and takes a majority vote. **Gradient boosting** (LightGBM, XGBoost) builds trees one after another, each correcting the previous ones' errors. **SVM** finds the boundary that best separates the classes. **Logistic regression** on embeddings is a "linear probe".
- **1D-CNN / TempCNN** slides small filters along the time axis to detect patterns such as a rapid green-up. **LSTM** and **GRU** read the series one date at a time and keep a memory of what came before.
- **Transformers** use attention: each date looks at all other dates and decides which matter most. **PSE-TAE** and **L-TAE** are designed for crop time series: PSE summarises the pixels inside a field and TAE/L-TAE applies temporal attention. **TSViT** applies a vision transformer to image time series.
- **U-Net** is an image segmentation network that compresses the image to capture context, then expands it back to label every pixel. ConvLSTM, U-TAE and 3D-CNN add the time dimension.
- **ViT** (vision transformer) cuts an image into patches and applies attention between them. Prithvi and SatMAE are ViTs.
- **MAE** (masked autoencoder) and **contrastive learning** are the two main self-supervised recipes. MAE hides parts of the input and learns to reconstruct them; contrastive methods (and Barlow Twins, used by TESSERA) learn that two views of the same location should match. See section 11.

Practical guidance:

- **Always build a baseline first:** Random Forest or LightGBM on monthly S2+S1 composites. It is usually within a few points of state of the art and gives you a reference to beat.
- **Pixel versus parcel.** If you have field boundaries, aggregate per field (mean or median of features or embeddings, or a set encoder like PSE) and predict one label per field. This removes salt-and-pepper noise and usually adds several F1 points. Without boundaries, use a majority filter or a small spatial model.
- **Class imbalance is the norm.** Minor crops can be under 1% of the area. Use class weights, stratified label sampling or focal loss, and report macro-F1 as well as overall accuracy.
- **Calibrate probabilities** (Platt, temperature scaling or isotonic regression) if you will threshold them or use them as strata.
- **Simple models can beat large ones under domain shift.** A 2025 study found a compact spectral-temporal CNN beat larger transformer and foundation-model approaches when transferring across geographies ([CropNet, Tong & Wang 2025](https://arxiv.org/pdf/2509.03497.pdf)).

## 5. Foundation models and embeddings

An **embedding** is a learned feature vector that compresses what a sensor stack observed at a location into a compact form, for example 64 or 128 numbers per pixel per year. A model is pretrained with self-supervision on huge amounts of unlabelled imagery; you then train only a small "head" on your labels. This works because pretraining has already learned phenology, texture and how sensors relate to each other. For crop work, the most useful models encode a **full season of time series per pixel**, because that is where crop identity lives.

### Two ways to consume them

- **Precomputed embedding fields (no deep learning needed).** Download or query vectors and treat them like 64 or 128 extra bands, then train Random Forest, logistic regression, k-NN or a small MLP. The fastest path from labels to map, and fine on a laptop for state-scale work.
- **Pretrained encoders (you run the model).** Feed your own time series into the encoder, extract features or fine-tune end to end. This gives control over season, dates and in-season use, but needs GPUs and an engineering pipeline. [TerraTorch](https://github.com/IBM/terratorch) and [TorchGeo](https://github.com/microsoft/torchgeo) wrap many models.

### Main options in late 2026

| Model | Type | Input | Output / access | Notes for crops |
| --- | --- | --- | --- | --- |
| [AlphaEarth Foundations / Satellite Embedding V1](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL) (Google DeepMind) | Precomputed field | S2, S1, Landsat, LiDAR, climate and more, over a calendar year | 64-D unit-length vectors, 10 m, annual from 2017; Earth Engine; CC BY 4.0 | Model v2.1 added the USDA CDL as a training target. Dataset version 1.1 regenerated the 2017 layer. Weights not open. GCS bucket is provider-pays since July 2026. |
| [TESSERA](https://arxiv.org/html/2506.20380v6) v1.1 (Cambridge and partners) | Precomputed field + open model | S1 + S2 pixel time series | 128-D int8, 10 m, annual, global 2017–2025; [geotessera](https://pypi.org/project/geotessera/); open weights and code | Strongest reported label efficiency on crop benchmarks. See 5b. |
| [TESSERA v2](https://huggingface.co/papers/2607.03949.md) | Open model family | Same, with variable-length time buckets | Students: Nano 1M, Small 7M, Medium 21M, Large 44M parameters; 128-D with Matryoshka prefixes (16/32/64/128) | Best average on a 29-task suite (0.611 vs 0.576 for v1 and 0.574 for AEF). Global v2 embeddings announced, not yet released. |
| Presto (NASA Harvest and partners) | Lightweight pixel time-series transformer | S1, S2, ERA5, DEM, monthly | Open weights; small enough for CPU | Used operationally in ESA WorldCereal ([Butsko et al. 2025](https://arxiv.org/html/2508.00858)). |
| [Prithvi-EO-2.0](https://arxiv.org/abs/2412.02732) (NASA/IBM) | Spatio-temporal ViT, 300M/600M | 4 dates of 6-band HLS, 30 m | Open on Hugging Face; TerraTorch | Beat U-Net on US multi-temporal crop segmentation (mIoU 50.7 vs 42.6, 600M model); Sen4Map F1 84.6. |
| [OlmoEarth](https://allenai.org/blog/olmoearth-models) (Ai2, Nov 2025) | Multi-sensor spatio-temporal model, Nano to Large (1.4M–300M) | Monthly S1/S2 and more, up to 12 months, 10 m | Open weights plus a no-code platform | Released crop-type and cropland fine-tunes. |
| SatMAE, CROMA, AnySat, Galileo, Clay, DOFA, SpectralGPT | Various MAE/contrastive models | Single-date or multi-temporal; some sensor-agnostic | Open weights | Mostly stronger on spatial than phenology-driven tasks. Compare on your data with a fixed protocol. |

### What the evidence says

- **Embeddings plus simple classifiers are competitive with few labels.** Examples include winter wheat and rotation mapping in China from limited labels ([ISPRS 2026](https://isprs-annals.copernicus.org/articles/XI-2-2026/865/2026/isprs-annals-XI-2-2026-865-2026.pdf)), national crop mapping in Morocco with AEF and FTW boundaries ([arXiv 2611.12681](https://arxiv.org/pdf/2611.12681)), US yield, tillage and cover-crop tasks ([Ma et al., "Harvesting AlphaEarth"](https://arxiv.org/abs/2601.00857v1)), and crop typing in Senegal where TESSERA beat AEF by 4–8 points ([Lisaius et al.](https://arxiv.org/html/2601.16900v1)).
- **They do not always win.** In the Senegal study, AEF sometimes underperformed handcrafted spectral-temporal features for crops, and produced implausible year-to-year cropland swings.
- **Transfer across regions remains fragile.** A controlled 2026 benchmark of Prithvi, SpectralGPT and SatMAE across four US states found clear geographic limits ([Shang et al. 2026](https://arxiv.org/abs/2606.29664)); see also [Chang et al.](https://arxiv.org/pdf/2409.09451.pdf).
- **Deploying is harder than benchmarking.** WorldCereal's lesson: define requirements first, adapt the model to your data, then test under real compute constraints ([Butsko et al. 2025](https://arxiv.org/html/2508.00858)).

### The usage ladder: climb only as far as validation tells you to

| Step | What you do | Labels needed | Compute | Use it to |
| --- | --- | --- | --- | --- |
| 1. Look | PCA or UMAP of embeddings to RGB; inspect clusters over known fields | None | Laptop | Check the signal exists; spot artefacts |
| 2. Similarity search | Cosine similarity to a handful of known pixels; threshold | 5–50 points | Laptop | Fast first map; find candidate training areas |
| 3. Clustering | k-means within cropland, then name clusters | None, then interpretation | Laptop | Discover crop sequences; design strata |
| 4. k-NN | Nearest-neighbour vote in embedding space | Hundreds | Laptop | Honest baseline for label efficiency |
| 5. Linear probe | Logistic regression on frozen embeddings | Hundreds | Laptop | How linearly separable the classes are |
| 6. RF / XGBoost / small MLP | Non-linear classifier on frozen embeddings | Hundreds to thousands | Laptop or one GPU | Usually the production model |
| 7. Spatial head | Light U-Net or 3×3 / 5×5 neighbourhood MLP on embedding patches | Polygons or dense patches | One GPU | Cleaner, field-shaped maps |
| 8. Fine-tune the encoder | Unfreeze and train on raw imagery | Thousands+ | GPU cluster, raw data | Only when frozen features clearly plateau |

### Practical recipe with precomputed embeddings

1. Sample embeddings at label locations. For fields, average the pixel vectors inside each polygon, shrunk inward by 10–20 m to avoid edge pixels.
2. Standardise per dimension (fit on training data only) for linear models, k-NN and MLPs. AEF vectors are already unit length; TESSERA floats are not. Trees need no scaling.
3. Train k-NN or logistic regression, then RF or LightGBM, then a small MLP. Keep whichever wins on spatially blocked validation, and plot a learning curve to see whether more labels would still help.
4. Compare against a raw-feature baseline (monthly S2+S1 composites) or a second embedding product. If embeddings do not win on your validation set, they are not the right choice for this region.
5. Predict wall to wall, then apply the cropland mask and/or field boundaries.
6. Use the embedding space for quality control: labels far from their class cluster, or nearest to a different class, are candidates for label error.

### Limits to keep in mind

- **Annual granularity.** One vector per calendar year cannot give separate per-season maps or in-season maps. It can still classify the sequence of crops within the year.
- **Opacity and versioning.** Dimensions have no physical meaning. Record the dataset version and never mix versions between training and prediction.
- **Leakage.** AEF v2.1 used the USDA CDL as a training target, so validating a US crop map against CDL-derived labels is partly circular.
- **Licence and reproducibility.** Check terms before commercial use. Prefer open models (TESSERA, Presto, Prithvi, OlmoEarth) where you need full reproducibility or on-premises processing.

## 5b. TESSERA in depth

TESSERA (Temporal Embeddings of Surface Spectra for Earth Representation and Analysis) is an open, pixel-wise foundation model from the University of Cambridge with partners at Aalto University, dClimate Labs and the University of Bristol. It turns a year of Sentinel-1 radar and Sentinel-2 optical observations into a 128-number embedding for every 10 m pixel on land. First released in 2025 and presented at CVPR 2026, it differs from AlphaEarth in that weights, training code and global embeddings are all open, so you can both download ready-made embeddings and run the model yourself ([paper v6](https://arxiv.org/html/2506.20380v6), [code](https://github.com/ucam-eo/tessera), [ESA](https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Tessera_AI_model_offers_accessible_way_to_view_Earth)).

### How it works

1. **Per-pixel time series ("d-pixels").** For each location, TESSERA collects all Sentinel-2 band values and all Sentinel-1 backscatter values over the year, plus a mask saying which observations are valid.
2. **Random sampling of valid dates.** In v1, each sequence is resampled to 40 valid time steps (with replacement when fewer exist). A learnable day-of-year encoding tells the model when each observation was taken.
3. **Two encoders, one per sensor.** An optical branch and a radar branch each use a linear projection, a 4-layer Transformer and GRU pooling, producing a 128-D vector each.
4. **Fusion.** The two vectors are concatenated and passed through a 2-layer MLP to give the final 128-D embedding.
5. **Self-supervised training with Barlow Twins.** Two different random sets of valid dates from the same pixel form two "views". The model learns to give the same embedding for both while keeping the 128 dimensions non-redundant, with a mix-up regulariser. A 16,384-D projector is used only in training. No labels are used.
6. **Compression.** Quantisation-aware training stores embeddings as int8, about 4× smaller, with negligible loss.

Training scale for v1: about 800 million d-pixels from 3,012 MGRS tiles (2017–2024), one epoch on 16 AMD MI300X GPUs. One year of global embeddings takes about 5 PB of raw Sentinel data and yields about 300 TB of int8 embeddings ([paper v6](https://arxiv.org/html/2506.20380v6)).

Step 5 is what makes TESSERA cloud-robust: because any subset of clear dates should give the same answer, a pixel with few clear observations still gets a meaningful embedding.

### TESSERA v2

[TESSERA v2](https://huggingface.co/papers/2607.03949.md) (2026) scales the approach: a 1-billion-parameter teacher pretrained on about 4.2 billion d-pixels, distilled into four students (Nano 1.07M, Small 7.1M, Medium 21M, Large 44M parameters). It replaces v1's fixed 40-step sampling with variable-length buckets, so no observations are discarded, and uses Matryoshka embeddings: the first 16, 32 or 64 of the 128 dimensions work on their own, with the 16-D prefix keeping about 92% of full performance. Student weights are on Hugging Face and the Medium student is the recommended default for new pipeline runs. The precomputed global embeddings you download today are still v1.1; v2 global embeddings for 2017–2025 are announced but not yet released.

### How to access it

- **geotessera Python library and CLI** ([PyPI](https://pypi.org/project/geotessera/), [docs](https://geotessera.readthedocs.io/en/latest/)): v0.11.1 (Nov 2026), Python 3.12+, MIT licence. The recommended `GeoTesseraZarr` class streams v1.1 embeddings for 2017–2025 from a public Zarr/Icechunk store, already dequantised to float32 in each tile's native UTM grid. Methods include `sample_points` (vectors at label locations), `read_region`, `read_patch`, `iter_region` (stream a region tile by tile) and `export_geotiffs`. The older NPY-tile `GeoTessera` class is deprecated.
- **AWS Open Data:** the same store is on S3 (`tessera-embeddings`, us-west-2) through the [Registry of Open Data](https://registry.opendata.aws/tessera/) ([AWS blog](https://aws.amazon.com/blogs/publicsector/tessera-global-earth-observation-embeddings-now-available-on-aws-open-data/)).
- **Model weights and pipeline** ([GitHub](https://github.com/ucam-eo/tessera)): download Sentinel-1/2 from Planetary Computer or AWS, stack by year, run inference, stitch. Use it for years, areas or season windows not in the published product.
- **Evaluation helper:** [`tessera-eval`](https://svr-sk818-web.cl.cam.ac.uk/keshav/blog/posts/2026-09-09-evaluating-downstream-tasks-with-tessera-embeddings.html) matches labelled polygons to embeddings and compares k-NN, RF, XGBoost and MLP under k-fold or spatial splits in one run.

A minimal workflow, using the commands shown on PyPI:

```bash
pip install geotessera
geotessera coverage --country uk
geotessera download --bbox '-3.0,53.4,-2.9,53.5' --year 2024 --output region/
```

```python
from geotessera import GeoTesseraZarr

gt = GeoTesseraZarr()          # v1.1 store, streamed
print(gt.years)                # [2017, ..., 2025]
files = gt.export_geotiffs(bbox, 2024, "region/", bands=[0, 1, 2])
```

### What you can do with it

| Use | How | Notes |
| --- | --- | --- |
| Crop type classification | Sample embeddings at labelled fields (mean per polygon); train RF, LightGBM, logistic regression or a small MLP | The authors recommend frozen embeddings with a 2-layer MLP for pixel tasks |
| Cropland mask | Binary head on embeddings | Combine with field boundaries for per-field output |
| Segmentation | Light U-Net on the 128-band embedding image | Cleaner field shapes than per-pixel classification |
| Regression: yield, biomass, canopy height | Regression head with field or plot measurements as targets | The paper reports biomass and canopy-height results |
| Change detection and rotation mapping | Compare a pixel's embedding across years | Detects rotation, pasture-to-crop conversion, abandonment |
| Label expansion and quality control | Similarity search from known examples; flag labels far from their class | Review candidates before training on them |
| Exploration and stratification | k-means clustering of embeddings | Useful for designing training and reference samples |
| Custom embeddings (section 11) | Run the open model on your own data or season windows | Avoids depending on published tiles |

### Reported results

The largest gains are on crop tasks with scarce labels. On Austrian crop classification with 1% of labels, TESSERA reached F1 66.2 against 37.2 for AlphaEarth and 32.7 for Presto; with 30% of labels, 82.1 against 56.4 and 57.9. It does not win everywhere: on PASTIS-R segmentation it scored mIoU 50.7, just behind AlphaEarth's 51.1 ([paper v6](https://arxiv.org/html/2506.20380v6)). In Senegal's groundnut basin, a study by members of the same group found TESSERA led AEF by 4–8 points on crop-type metrics with more plausible year-to-year change; the group's evaluation guide also shows macro-F1 0.80 for 10-way crop typing on 349 parcels with Random Forest on embeddings alone ([Lisaius et al.](https://arxiv.org/html/2601.16900v1); [evaluation blog](https://svr-sk818-web.cl.cam.ac.uk/keshav/blog/posts/2026-09-09-evaluating-downstream-tasks-with-tessera-embeddings.html)). These comparisons come from the authors' group; test on your own region before relying on them.

### Limitations

- **Needs enough clear optical observations.** Version 1 reported that performance holds until Sentinel-2 valid observations drop below about 20 per year, then degrades markedly. Check very cloudy regions.
- **Annual product.** Published embeddings summarise one calendar year. With the open pipeline you can produce embeddings for your own windows, at your own compute cost: about 1 TB of scratch storage and 128 GB RAM per 100 km tile, and roughly 10 hours on a 128-core CPU plus an NVIDIA A30 for a 110 km square. Linux only.
- **Sentinel-1/2 only.** No Landsat, LiDAR or climate inputs, unlike AlphaEarth: simpler and reproducible, but less context.
- **Licence.** The GitHub README says embeddings and weights are CC0 (attribution requested); the AWS registry lists CC-BY-SA. Cite the paper and confirm the current terms before publishing derived products.
- **Storage.** 128 bytes per pixel is about 1.3 GB per 1,000 km² in int8. Sample, mask to cropland and stream tiles rather than downloading whole regions.
- **Opacity.** Dimensions are not interpretable; explain results with confusion matrices, PCA maps and raw-data temporal profiles.

## 6. Labels and reference data

Labels are the most expensive part of a project and the most common reason it fails. Keep two separate sets from the start. **Training labels** can be opportunistic and biased; their job is to teach the model. **Reference (validation) data** must come from a probability sample; its job is to measure the map and estimate area. Never reuse one as the other. Section 8 explains how to build the probability sample.

Where to get training labels:

- **Field surveys.** The windshield or roadside method (GPS plus photo, recorded with ODK or KoboCollect), or transects along roads. Cheap but biased toward accessible areas, so record that.
- **Administrative data.** Parcel declarations such as EU LPIS/IACS (harmonised in EuroCrops), the USDA CDL, AAFC in Canada, and property registries such as Brazil's CAR. Very large volumes, but check for declaration errors and mismatched dates.
- **Visual interpretation** of very-high-resolution imagery together with Sentinel-2 NDVI and Sentinel-1 VH time-series profiles. Works well for cropland versus non-cropland and for crops with distinctive profiles (rice, double crops, orchards); unreliable for separating similar cereals.
- **Open datasets:** WorldCereal reference data, CropHarvest, EuroCrops/EuroCropsML, PASTIS, Fields of The World (boundaries), Source Cooperative collections and LUCAS in the EU.
- **Label expansion** using embedding similarity search or active learning. Review candidates before training on them.

Good practices:

- Plan for at least 100–300 fields per class, spread across the region's agro-ecological zones. Geographic diversity matters more than raw count.
- Label fields, not pixels, and sample pixels inside each field with an inward buffer. Keep a field ID so train/test splits never split a field.
- Record the observation date and season. A field seen in May may hold a different crop in October.
- Label crop **sequences** in multi-cropping regions, not only the crop of interest.
- Follow a written labelling protocol with class definitions and edge cases (intercropping, fallow, failed crop). Double-label a subset to measure agreement, record interpreter confidence, and keep an "uncertain" flag.
- Treat official statistics as **benchmarks, not labels**: fitting to them and then "validating" against them is circular.

### Example: Brazilian reference sources

| Source | What it is | Spatial unit | Use it for | Caveats |
| --- | --- | --- | --- | --- |
| [IBGE PAM](https://www.ibge.gov.br/en/statistics/economic/agriculture-forestry-and-fishing/16764-cereals-legumes-and-oilseeds-pam2.html) | Annual municipal crop statistics; reports "Milho 1ª safra" and "Milho 2ª safra" separately | Municipality | Benchmark for area estimates; where crops are grown | Survey and informant-based; released around September–October of the following year |
| IBGE LSPA | Monthly in-season forecasts of area and production | State | In-season comparison | Forecast, revised monthly |
| CONAB surveys and [crop mapping](https://www.gov.br/pt-br/servicos/obter-informacoes-sobre-mapeamento-das-areas-agricolas) | Crop-year area by state; satellite maps of summer crops (1st and 2nd safra), cotton, rice, coffee, sugarcane and winter crops for some states and years | State; maps where available | Second benchmark; possible training data | Coverage varies; treat maps as model outputs, not truth |
| [MapBiomas](https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2025/08/Agriculture-and-Forest-Plantation-Appendix-ATBD-Collection-10-v2.pdf) Collection 10 | Annual Landsat land-use maps 1985–2024 (Random Forest and U-Net) with soybean, cotton, sugarcane, rice, other temporary crops, coffee, citrus, oil palm | 30 m pixel | Cropland mask; excluding non-agricultural land | Maps only the **first** crop cycle; no maize class and no second-crop product |
| CAR / SIGEF | Rural property and parcel polygons | Property | Boundaries, stratification | Property is not field; can be outdated |
| Field data and farm records | Points or polygons with crop sequence | Field | Best training and reference data | Expensive; often clustered near roads |

## 7. Training design, generalisation and domain shift

A random pixel split will overstate accuracy, often by 10–30 points, because neighbouring pixels from the same field or region end up in both training and test sets. They share soils, weather, management and sowing dates. Design the splits to match how the model will actually be used.

- **Spatial blocking.** Split by field ID at minimum. Better, split by spatial blocks (10–50 km) or administrative units (leave-one-region-out) when the map must cover areas without labels. Tools: scikit-learn `GroupKFold` with field or block IDs, spatial block CV, or k-fold nearest-neighbour distance matching (kNNDM, R package CAST).
- **Report the spread.** Give fold-to-fold variation, not just the mean, and use learning curves to judge whether more labels would still help.
- **Temporal hold-out.** If the model will run on next year's data, test on a held-out year. Weather shifts phenology by weeks; training across several years makes models much more robust.
- **Shifting the calendar.** For transfer between hemispheres or climate zones, align time series to the local crop calendar rather than to calendar months.
- **Domain adaptation options:** fine-tune with a few local labels (usually the most effective); align features or normalise per region; pseudo-label or self-train on the target region; or use foundation-model encoders, which tend to degrade less but still degrade.
- **Area of applicability.** Flag pixels whose features or embeddings lie outside the range seen in training, for example by distance to the nearest training sample in embedding space, and report them as low confidence.
- **Calibration.** Calibrate probabilities if you will threshold them, use them as strata, or combine them with other estimates.
- **Tuning.** Keep a separate validation fold for hyperparameters. The test fold is touched once.
- **Cross-validation is for model selection.** The final accuracy and area estimate come from the independent probability sample in section 8.

## 8. Validation and statistically valid area estimation

Counting mapped pixels gives a biased area: every commission and omission error moves the total, and they rarely cancel. Use the map as a stratification, estimate area from a probability sample of reference observations, and report it with a confidence interval. This is the standard set out by [Olofsson et al. 2014](https://doi.org/10.1016/j.rse.2014.02.015) and the [CEOS LPV good-practice protocol v1.1 (2025)](https://lpvs.gsfc.nasa.gov/PDF/CEOS_WGCV_LPV_Land_Cover_protocol_Nov2025_V1.1.pdf), and it is what statistical agencies expect.

### Reference data and probability sampling, explained

**Reference data** is the answer key used to grade the map: locations where you determine the true crop as reliably as you can, using evidence better than the map itself, then compare with what the map says there. It plays the role a census enumerator's visit plays in a survey.

|  | Training labels | Reference data |
| --- | --- | --- |
| Purpose | Teach the model | Measure accuracy and estimate area |
| How locations are chosen | Anywhere convenient: roadsides, partner farms, registries, clear examples | By a random procedure with known probabilities |
| When collected | Before or during modelling | After the map is final, using it as strata |
| Can it be biased? | Yes, and that is acceptable | No; bias here makes the area wrong |
| Interpreter sees the map? | Not relevant | No, labels are decided blind to the map |
| Used for training? | Yes | Never |

Training labels cannot grade the map: they cluster where data was easy to get, and the model has already learned from them. Accuracy measured on them describes those easy places, not the whole region.

A **probability sample** is one where chance, not a person, picks the locations, and each location's chance of being picked is known in advance. Known chances let each point be weighted by the area it represents, which gives an unbiased estimate and a standard error. Roadside points, fields a partner happened to share, or points chosen because the crop was obvious are not probability samples.

**How weights work.** In the worked example below, the "mapped soy" stratum covers 300,000 ha and gets 100 points, so each point stands for 3,000 ha. The "mapped not soy" stratum covers 700,000 ha with 100 points, so each stands for 7,000 ha. The 5 soy points found in "not soy" add 5 × 7,000 = 35,000 ha the map missed; the 10 non-soy points in "soy" remove 10 × 3,000 = 30,000 ha wrongly mapped. Net: 300,000 − 30,000 + 35,000 = 305,000 ha. The stratified formula does exactly this.

### Step by step: building the reference sample

1. **Freeze the final map.** The sample is drawn from the map you will publish. If the map changes later, keep the original strata and weights in the analysis.
2. **Choose the sampling unit:** a pixel, a small block (e.g. 3 × 3 pixels) or a field. Use the same unit for the map comparison and the area calculation.
3. **Define the strata.** Usually one per map class, plus a buffer stratum (e.g. 30–60 m) around the main crop classes where omissions concentrate. Give a major confuser its own stratum so its confusion with the target is measured directly.
4. **Decide the sample size** from each stratum's map share Wᵢ, its expected user's accuracy Uᵢ, and the target standard error of overall accuracy S(Ô) (formula below). With W = 0.30 and 0.70, U = 0.85 and 0.95, and S(Ô) = 0.01, n ≈ 674. Then give rare classes at least 50–100 points and spread the rest roughly in proportion to area.
5. **Draw random points in each stratum** (Earth Engine `stratifiedSample`, QGIS random points, R or Python), plus some pre-drawn spares per stratum.
6. **Label each point blind (response design).** Best evidence first: a field visit; a farmer or registry record for that season; very-high-resolution imagery from the right dates; the Sentinel-2 index curve and radar time series for that pixel. Record the label, a confidence level and a note. Have a second interpreter check 10–20% and resolve disagreements.
7. **Handle hard points honestly.** Never move a point or swap it for an easier one. If one truly cannot be labelled, record why, use the next spare from the same stratum, and report how many were affected.
8. **Analyse:** the area-weighted error matrix, accuracies, areas and confidence intervals.

Do reference points need field visits? No. They need evidence more reliable than the map. For cropland versus non-cropland, careful image interpretation is usually enough. For telling similar crops apart, combine time-series profiles with field visits or farmer records for a subset.

### The estimator

With Wᵢ the mapped share of stratum i, nᵢₖ the number of stratum-i sample units whose reference label is k, nᵢ the stratum sample size and A the total area, the estimated area proportion and area of class k are:

```latex
\hat{p}_{k} = \sum_i W_i \frac{n_{ik}}{n_i}, \qquad \hat{A}_k = A \times \hat{p}_{k}
```

Its standard error, with the 95% interval Âₖ ± 1.96 × A × SE:

```latex
SE(\hat{p}_{k}) = \sqrt{\sum_i W_i^2 \, \frac{\frac{n_{ik}}{n_i}\left(1-\frac{n_{ik}}{n_i}\right)}{n_i-1}}
```

Sample size for a target standard error S(Ô) of overall accuracy:

```latex
n \approx \left( \frac{\sum_i W_i S_i}{S(\hat{O})} \right)^2, \qquad S_i = \sqrt{U_i (1 - U_i)}
```

If your strata differ from the map classes (for example a buffer stratum), compute per stratum and sum, as Stehman (2014) shows.

### Worked example (illustrative numbers)

A 1,000,000 ha region is mapped into two strata: "soy" covers 30% (W = 0.30) and "not soy" 70% (W = 0.70). An interpreter checks 100 random points in each stratum without seeing the map.

| Stratum | Mapped share (W) | Points checked | Reference says soy | Share soy |
| --- | --- | --- | --- | --- |
| Mapped soy | 0.30 | 100 | 90 | 0.90 |
| Mapped not soy | 0.70 | 100 | 5 | 0.05 |

- Estimated soy share = 0.30 × 0.90 + 0.70 × 0.05 = 0.305, so **305,000 ha**. Pixel counting would have said 300,000 ha.
- SE = √(0.30² × 0.90 × 0.10 / 99 + 0.70² × 0.05 × 0.95 / 99) ≈ 0.0178, so the 95% interval is **±35,000 ha**.
- User's accuracy for soy is 90%. Producer's accuracy is 0.27 / 0.305 ≈ 89%: most missed soy hides in the large "not soy" stratum, which is why a buffer stratum helps.
- With 200 points per stratum and the same error rates, the interval shrinks to about ±25,000 ha. Halving the interval takes roughly four times as many points.

You can now report "305,000 ± 35,000 ha at 95% confidence", which a pixel count can never give.

### Metrics

| Metric | What it tells you | Notes |
| --- | --- | --- |
| Error matrix in area proportions | Which classes are confused, weighted by area | Never report it as raw sample counts |
| User's accuracy (precision) | Of what is mapped as the class, how much really is | Commission error = 1 − UA |
| Producer's accuracy (recall) | Of the true class, how much the map caught | Omission error = 1 − PA |
| Overall accuracy | Share of area correctly mapped | Dominated by large classes; can hide a poor target class |
| F1 and macro-F1 | Balance of precision and recall, per class or averaged | Good for comparing models, not for official reports |
| Area estimate with 95% CI | The number you actually report | From the stratified estimator |

Cohen's kappa is common in older literature but discouraged for reporting map accuracy; use user's and producer's accuracy instead.

Other things worth knowing:

- **Regression and ratio estimators** (FAO and JRC/MARS traditions) use the map as an auxiliary variable when an area-frame survey exists (USDA NASS June Area Survey, LUCAS, national frames). Precision gains are often large.
- **Small-area estimates** (per municipality) need many more samples or model-based small-area estimation. Plan for this explicitly.
- **Calibrating to official totals** is common operationally but makes the estimate no longer independent; report it separately.
- **Compare totals with official statistics** (IBGE in Brazil, USDA, Eurostat) as a sanity check, not as ground truth. Census and declaration data have their own errors.

## 9. Field boundaries and object-based outputs

Field polygons turn a noisy pixel map into a clean per-field product, let you aggregate embeddings, and give users the unit they actually manage. Without a national parcel registry, start from [Fields of The World Global](https://source.coop/ftw/global-data): an open 10 m map for 2024–2025 produced by the PRUE model (a U-Net with an EfficientNet-B7 encoder) on Sentinel-2 mosaics, with a 500 m confidence layer and a reported mean pixel recall of 0.85 across 24 countries ([Robinson et al. 2026](https://arxiv.org/abs/2605.11055); [Kerner et al., AAAI 2025](https://ojs.aaai.org/index.php/AAAI/article/view/35034)).

- **Fine-tune locally** where the confidence layer is low or fields are small, using the FTW baselines, SAM-style models prompted with field centres, or multi-task U-Nets predicting extent, boundary and distance.
- **Out-of-domain sensitivity.** FTW-trained models are sensitive to brightness, image date, resolution and receptive field outside their training domain ([arXiv 2603.27101](https://arxiv.org/html/2603.27101v1)). Check them visually in your region.
- **Annual fields versus permanent units.** Boundaries change with rotation and farm management; use the year that matches your crop map. Property registries (such as CAR) record properties, not fields.
- **Polygons improve the map, not the statistics.** Area estimates still need the reference sample.

## 10. Infrastructure, tooling and compute

Pick the platform by where the data lives and how much control the model needs. A good default is Earth Engine for AEF embeddings and quick classical models, geotessera for TESSERA, and a Python/STAC stack for deep learning.

| Need | Tools |
| --- | --- |
| Data access and compositing | Google Earth Engine (AEF embeddings, S1/S2, Cloud Score+); Microsoft Planetary Computer, Copernicus Data Space and AWS Earth Search via STAC (`pystac-client`, `odc-stac`, `stackstac`); openEO (used by WorldCereal) |
| Embedding access | [geotessera](https://pypi.org/project/geotessera/) (`GeoTesseraZarr`; CLI `coverage`, `download`, `visualize`, `webmap`); Earth Engine `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL` |
| Python raster stack | rasterio, xarray, rioxarray, Dask, Zarr, GeoPandas, shapely, exactextract, GDAL |
| Classical ML | scikit-learn, LightGBM, XGBoost; `ee.Classifier` in Earth Engine; [`tessera-eval`](https://svr-sk818-web.cl.cam.ac.uk/keshav/blog/posts/2026-09-09-evaluating-downstream-tasks-with-tessera-embeddings.html) for quick comparisons on TESSERA |
| Deep learning and foundation models | PyTorch, [TorchGeo](https://github.com/microsoft/torchgeo), [TerraTorch](https://github.com/IBM/terratorch), Hugging Face; Presto, TESSERA and OlmoEarth repos |
| Spatial CV | `GroupKFold` with field or block IDs; spatial block CV; kNNDM (R CAST) |
| Labelling and field data | QGIS with time-series plugins, ODK/KoboCollect, Collect Earth Online, CVAT/Label Studio for boundaries |
| Area estimation | Stratified-estimator scripts in R or Python (e.g. the mapaccuracy R package), CEOS/SEPAL tools, Collect Earth Online for sample interpretation |
| Tracking and reproducibility | Git, DVC or lakeFS for data, MLflow or Weights & Biases, pinned dataset versions, STAC metadata on outputs |

Rough compute budgets:

- **Classical model or embeddings over a large state:** hours in Earth Engine; training on a few thousand embedding samples takes seconds to minutes on a laptop.
- **Wall-to-wall prediction with TESSERA:** about 1.3 GB of embeddings per 1,000 km². One 0.1° tile is about 120 km² near the equator, so a large region runs to thousands of tiles. Keep only tiles that intersect the cropland mask, stream each with `iter_region`, write a probability GeoTIFF, and record finished tiles so a crash resumes. A cloud VM in the same region as the store (AWS us-west-2) turns days into hours.
- **Custom TESSERA embeddings:** about 1 TB scratch and 128 GB RAM per 100 km tile, GPU strongly recommended.
- **Fine-tuning Presto:** one GPU, hours. **Prithvi-600M on image time series:** multi-GPU, days.
- **Country-scale deep-learning inference:** distributed tiling and storage measured in terabytes.

A clean project layout helps: `labels/` (training and reference GeoPackages), `features/` (sampled embeddings as Parquet), `models/`, `maps/` (per-tile probability rasters), `estimates/` (sample, error matrix, area with CI). Keep the reference sample in a separate file that training code never reads.

## 11. Building an in-house pipeline without public embeddings

An organisation that does not want to depend on public precomputed embeddings can build the same capability in-house: its own Sentinel-1/2 datacube, supervised time-series models, and finally a self-supervised encoder that produces its own embeddings. A strong supervised pipeline gets you most of the quality; the in-house encoder is the last stage of improvement, not the first.

If the concern is dependence on a third-party product rather than on outside code, open model code and weights (Presto, TESSERA v1/v2, Prithvi, OlmoEarth) can run entirely on your own infrastructure. The embeddings they produce are private, versioned and computed for the seasons you choose. TESSERA v2's small students (1–21M parameters) make this cheaper than it was. Check each licence before commercial use.

### Why build it in-house

- **Season-specific representations** instead of one vector per calendar year, giving separate maps for each crop in a double-cropping system.
- **In-season updates** every 1–2 weeks rather than after the year ends.
- **Proprietary data** (client farm records, field campaigns) can feed pretraining and fine-tuning.
- **Control** over versions, licences and continuity: no risk of an external dataset changing or disappearing.

### Pipeline components

1. **Data layer (own datacube).** Ingest Sentinel-2 L2A, Sentinel-1 terrain-corrected backscatter and optionally Landsat/HLS via STAC. Apply a strong cloud and shadow mask and keep it as a band. Store on one CRS and 10 m grid as Zarr or COG, with versioned processing. Keep two forms: regular 10-day gap-filled composites, and raw irregular observations with masks for transformer models.
2. **Labels and boundaries.** Build a label database (field ID, crop, season, observation date, source, confidence) from field campaigns, client data and cross-checked registries. Take polygons from clients or an in-house segmentation model. Set aside the independent reference sample from day one.
3. **Models in three stages.**
   - *Stage A, baseline:* LightGBM or Random Forest on per-field features (monthly bands, indices, harmonics, radar statistics). Fast, and becomes the benchmark.
   - *Stage B, supervised temporal deep learning:* L-TAE, PSE-TAE, TempCNN or a small transformer at pixel or parcel level. Train on randomly truncated sequences so the same model makes in-season predictions.
   - *Stage C, own foundation model:* self-supervised pretraining on the unlabelled archive across all regions and years, using masked reconstruction (Presto-style) or Barlow Twins on random subsets of cloud-free dates (TESSERA-style, which makes it cloud-robust). Export embeddings per pixel or field and season, train light heads per crop, client or region, and fine-tune end to end where labels are plentiful.
4. **Season logic and post-processing.** Align time series to the crop calendar, run separate models per season where there is double cropping, apply a cropland mask and per-field majority vote, and optionally use rotation priors from previous years.
5. **Validation and area estimation.** Spatially and temporally blocked splits for model selection; official areas from the reference sample with the stratified estimator (section 8).
6. **Operations (MLOps).** A model registry and versioned data and embeddings. Monitor drift, for example how far the embedding distribution moves from last year's. Run an active-learning loop that routes uncertain or out-of-distribution fields to labellers. Retrain annually and update in-season models during the season.

### Stage B versus Stage C

The real difference is what each stage learns from, not the network. Stage B learns only from labelled fields. Stage C first learns from all the unlabelled satellite data and only afterwards uses labels. Both can use the same architecture.

- **Stage B** sees a field's time series with its label and is trained to predict the crop. It is simple and very good where labels are plentiful and conditions resemble the training data, but everything it knows comes from those fields; a new region, unusual year or new legend means retraining.
- **Stage C** has two phases. First, self-supervised pretraining on the whole archive (billions of time series against perhaps 20,000 labelled fields), with a task the data checks by itself: reconstruct hidden dates or bands, or give matching embeddings for two random sets of clear dates. The result is an encoder that turns any pixel's time series into an embedding, your own equivalent of AlphaEarth or TESSERA. Second, small heads are trained on the labels, or the encoder is fine-tuned.

|  | Stage B | Stage C |
| --- | --- | --- |
| Learns from | Labelled fields only | All unlabelled data first, then labels |
| Training objective | Predict the crop label | Phase 1: reconstruct hidden data or match views; phase 2: predict the crop |
| Main product | A crop classifier | A reusable encoder plus small heads |
| New task or legend | Train a new model | Train a new head in minutes |
| New region or year with few labels | Often degrades noticeably | Usually degrades less |
| Cost | One GPU, hours | Several GPUs, days for pretraining; heads are then cheap |
| When it wins | Many labels, stable region | Few labels, many regions or tasks, cloudy areas |

An analogy: Stage B is like teaching someone to identify crops only from labelled photos. Stage C is like having them first spend years watching fields grow across the country without anyone naming the crops, then showing them the labelled photos. The second person needs far fewer examples and copes better somewhere new. Even so, Stage C should replace Stage B only if it wins on held-out regions and years.

### Rollout (approximate timing)

1. **Months 0–2:** legend, regions and seasons defined; ingestion and datacube running; labels cleaned; reference sample designed.
2. **Months 2–4:** Stage A baseline per region and season; validation and area-estimation workflow; first product shipped.
3. **Months 4–8:** Stage B temporal models and in-season prediction, compared against the baseline on blocked splits.
4. **Months 6–12:** Stage C encoder pretrained (or an open encoder such as TESSERA v2 adopted); heads moved onto it only if they beat Stage B on held-out regions and years.
5. **Ongoing:** active learning, annual retraining, drift monitoring, an area report each season.

Compute: Stages A and B run on CPUs or one GPU. Pretraining a Presto-sized encoder takes days on a few GPUs; a Prithvi-scale image model much more. Producing embeddings for a whole country each year is mostly a storage and tiling job.

## 12. Project roadmap and checklist

The pipeline has two tracks that must stay separate (see the workflow diagram above). Training labels never enter the statistical track, and the reference sample never enters training. Tick items off as the project moves.

### Phase 1: Scoping

- [ ] Products chosen (mask, type map, area, boundaries) and users named
- [ ] Legend, class rules, season definition, minimum mapping unit and required area precision written down
- [ ] Crop calendar per region collected; benchmark statistics identified

### Phase 2: Data and labels

- [ ] Study area gridded; imagery or embeddings accessible in one CRS and grid; coverage checked
- [ ] Cropland mask prepared on the same grid
- [ ] Training labels collected across zones and years, with field IDs, observation dates and crop sequences
- [ ] Labelling protocol written; agreement between labellers measured

### Phase 3: Modelling

- [ ] Embeddings explored visually (PCA maps, similarity search)
- [ ] Baseline (RF or LightGBM on composites) trained with spatially blocked validation
- [ ] Embedding and foundation-model variants compared under the same protocol, with learning curves
- [ ] Per-field aggregation, cropland mask and post-processing applied
- [ ] Out-of-region and out-of-year tests passed; area of applicability flagged

### Phase 4: Accuracy and area

- [ ] Stratified reference sample designed from the final map, sample size chosen from the target standard error
- [ ] Blind interpretation completed, with quality control on a subset
- [ ] Area-weighted error matrix, user's and producer's accuracy, and area estimates with 95% intervals reported, beside the pixel count

### Phase 5: Delivery and operations

- [ ] Maps published as COG with STAC metadata, model card and data versions
- [ ] Comparison with official statistics documented and differences explained by region
- [ ] Retraining plan (annual or in-season) and drift monitoring in place

### Rerunning for other regions and years

Crop-area projects are usually rerun, so write the pipeline as code driven by a per-region, per-year configuration rather than as a one-off notebook.

- **Put everything that varies in a config file:** study-area boundary, crop year, class list and confusers, crop-calendar window, cropland-mask source and year, benchmark tables, embedding product and version, output paths.
- **Keep the steps as reusable functions:** tile listing, embedding sampling, training with grouped spatial CV, tile-by-tile prediction, reference-sample drawing and the stratified estimator. None should name a specific region.
- **Expect to relabel per region.** Confusers, calendars and field sizes change. A model from one region can seed the next, but check it on a geographic hold-out and add local labels.
- **Always draw a new reference sample** for each region and year: an area estimate is valid only for the population its sample was drawn from.
- **Keep a run log** of model version, label counts, CV scores, error matrix and area with CI for every run, so results stay comparable.

## 13. Common pitfalls

Most failed crop-area projects fail on design, not on model choice.

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Random pixel split | 95%+ accuracy in tests, poor maps | Split by field and region; hold out a year |
| Pixel counting for area | Area differs from statistics by 10–40% | Stratified sample plus design-based estimator |
| Training labels reused for validation | Optimistic, unrepresentative accuracy | Independent probability sample, drawn after the map is final |
| Official statistics used as labels | Circular "validation" | Use them only as benchmarks |
| Roadside-only labels | Errors far from roads | Add remote interpretation or stratified field visits |
| Vague class definitions | Inconsistent labels, unexplained disagreement with statistics | Written rules for intercropping, silage, failed and replanted fields |
| Missing confuser classes | Model learns "any second green-up is the target crop" | Label crop sequences and confusers explicitly |
| Crop-year mismatch | Labels or statistics compared with the wrong year | Align crop year, calendar year and the statistics' assignment rules |
| Annual embeddings for per-season or in-season maps | Second crop missing or confused; no in-season output | Classify the sequence, or use seasonal composites or a time-series encoder |
| Land-use maps treated as crop maps | Second crop invisible | Check what the product maps (e.g. MapBiomas maps only the first cycle) |
| Validation against data the embedding saw | Inflated accuracy (e.g. AEF and CDL) | Validate against independent reference data |
| Mixing dataset versions or years | Sudden shifts in the map | Pin versions; retrain per year or train on several years |
| Assuming embeddings always win | Worse results than a simple baseline in some regions | Always benchmark against handcrafted features |
| Unnormalised embeddings in k-NN or linear models | Poor, unstable scores | Standardise using training statistics only |
| Downloading a whole region's embeddings | Terabytes of storage, stalled pipelines | Mask to cropland and stream tiles |
| Ignoring rare classes | High overall accuracy, unusable minor crops | Macro-F1, class weights, oversampled reference strata |
| Overall accuracy or kappa as the headline | A weak target class hidden behind a good average | Report user's and producer's accuracy and the area with its CI |
| Clouds in the growing season | Gaps and misclassification in wet regions | Add S1 SAR; use cloud-robust embeddings |
| Ignoring licence and attribution | Problems when publishing products | Cite and follow terms for TESSERA, AEF, MapBiomas and statistics providers |

## Glossary

Terms are grouped by topic and sorted alphabetically within each group.

### Agriculture and reference data

| Term | Meaning |
| --- | --- |
| CAR | Cadastro Ambiental Rural, Brazil's rural environmental registry of property boundaries. Useful context, but it records properties rather than crops. |
| CDL | USDA Cropland Data Layer, an annual 30 m crop type map of the United States. Often used as labels; AlphaEarth v2.1 was trained with it. |
| CONAB | Brazil's national supply company; publishes crop-year area and production surveys and some satellite crop maps. |
| Crop calendar | Typical planting, growing and harvest dates of each crop in a region. Used to set feature windows and align time series. |
| Cropland mask | A map of cultivated versus non-cultivated land, used to limit where crop types are predicted. |
| Double cropping / multi-cropping | Two or more crops on the same field in one year, such as soy followed by second-season maize in Brazil, or rice–wheat in South Asia. |
| IBGE PAM / LSPA | Brazil's annual municipal crop statistics (PAM) and monthly in-season crop forecasts (LSPA). PAM reports first- and second-season maize separately. |
| LPIS / IACS | The EU's parcel identification and subsidy declaration systems; EuroCrops harmonises them across countries. |
| LUCAS | The EU's land use and land cover area-frame survey, with field-visited points every three years. |
| MapBiomas | Brazilian initiative producing annual 30 m land-use maps from Landsat since 1985; maps only the first crop cycle. |
| Phenology | The seasonal life cycle of a crop: emergence, growth, flowering, senescence, harvest. Crops are told apart mostly by its timing and shape. |
| Safrinha | Brazil's second-season crop, usually maize sown right after the soy harvest. |
| Windshield (roadside) survey | Recording crops in fields beside roads. Cheap, but biased toward accessible areas. |
| ZARC | Brazil's agricultural climate-risk zoning, which sets recommended sowing windows per municipality and crop. |

### Satellite data and formats

| Term | Meaning |
| --- | --- |
| Cloud mask | A layer flagging pixels covered by cloud or shadow. Cloud Score+ and s2cloudless are widely used for Sentinel-2. |
| COG | Cloud-optimised GeoTIFF: a raster file arranged so software can read just the part it needs over the internet. |
| CRS | Coordinate reference system: how coordinates map to places on Earth. All layers should share one CRS and grid. |
| Datacube | A stack of images on one grid over time (x, y, time, band), stored so per-pixel time series are easy to read. |
| d-pixel | TESSERA's term for one pixel's full time series of band values plus a mask of valid dates. |
| HLS | Harmonized Landsat Sentinel-2: Landsat 8/9 and Sentinel-2 processed to a common 30 m grid and calibration, giving a clear look every 2–3 days on average. Input to Prithvi-EO-2.0. |
| Icechunk / Zarr | Zarr stores large multi-dimensional arrays in chunks, well suited to cloud datacubes; Icechunk adds versioned transactions on top. TESSERA embeddings are served this way. |
| MGRS tile / UTM zone | Standard ways of dividing the Earth into tiles and map zones. Sentinel-2 data comes in about 110 × 110 km MGRS tiles. |
| openEO | An open standard and service for cloud processing of Earth observation data, used by WorldCereal. |
| STAC | SpatioTemporal Asset Catalog: a standard way to search and describe satellite images and other geospatial files. |
| VHR | Very-high-resolution imagery (below about 1–2 m), used for visual interpretation of reference points. |

### Machine learning

| Term | Meaning |
| --- | --- |
| Active learning | Choosing which new samples to label where the model is most uncertain, to get the most improvement per label. |
| Area of applicability | The region of feature space where the model has seen enough similar training data to be trusted. |
| Barlow Twins | Self-supervised method: two views of the same input must give matching embeddings, while each dimension carries different information. Used by TESSERA. |
| Calibration | Adjusting predicted probabilities so that "80% soy" means soy about 80% of the time. |
| Class imbalance / focal loss | Rare classes get ignored by default; class weights or focal loss counter this. |
| Cloud-robust | Still accurate when many optical images are cloudy: achieved with radar, multi-sensor fusion, or training to give the same output whatever clear dates exist. |
| Cross-validation, spatially blocked | Repeated train/test splits where test parts are whole regions or blocks, so similar neighbouring pixels never sit on both sides. |
| Day-of-year encoding | Telling a model when each observation was taken, so it can compare seasons even with irregular dates. |
| Distillation (teacher / student) | Training a small "student" model to reproduce a large "teacher". TESSERA v2's 1–44M-parameter students come from a 1B teacher. |
| Domain shift / drift | A difference between training data and new data (region, year, sensor, weather), or a gradual change over time. The main cause of accuracy loss in practice. |
| Embedding | A learned vector (e.g. 64 or 128 numbers per pixel) summarising what sensors observed at a location over a period. Dimensions have no direct physical meaning. |
| Encoder (backbone) | The large pretrained part of a model that turns raw satellite time series into embeddings. |
| Fine-tuning | Training the head and also adjusting the encoder's weights on your labels. More accurate with plentiful labels, but more expensive. |
| Foundation model | A large model pretrained on broad unlabelled data that can be adapted to many tasks with few labels. |
| Head | The small final part of a model mapping embeddings to the answer: a linear layer, logistic regression, small MLP, or even RF, k-NN or LightGBM. One encoder can serve many heads (a crop-type head, a cropland-mask head, one per client legend); only heads are retrained when labels change. |
| k-NN | Classifies a sample by the majority label of its k most similar training samples. A simple, strong test of embedding quality. |
| Leakage | Information from the test data or the label source slipping into training and inflating accuracy. |
| Linear probe | A linear classifier (usually logistic regression) trained on frozen embeddings to test how linearly separable the classes are. |
| Matryoshka embedding | An embedding trained so that its first 16, 32 or 64 dimensions work on their own, trading accuracy for storage. Used by TESSERA v2. |
| MLOps / model registry | Practices and tools for running models in production: versioning, tracking, deployment, monitoring. |
| MLP | Multi-layer perceptron: a basic neural network of a few fully connected layers; a common head. |
| Pseudo-labelling | Using a model's confident predictions in a new region as extra training labels. |
| Quantisation (int8) | Storing numbers as 8-bit integers instead of 32-bit floats, cutting storage about 4×. |
| Salt-and-pepper noise | Isolated misclassified pixels inside fields, removed by per-field aggregation or majority filters. |
| Self-supervised learning | Training on unlabelled data with a task the data checks by itself, such as reconstructing hidden parts or matching two views. |

### Accuracy and statistics

| Term | Meaning |
| --- | --- |
| Buffer stratum | An extra sampling stratum along the edges of a mapped class, where omissions concentrate. |
| Cohen's kappa | A chance-corrected agreement statistic, common in older literature but discouraged for reporting map accuracy. |
| Confidence interval (95%) | A range expected to contain the true value in 95% of repeated samples, e.g. 305,000 ± 35,000 ha. |
| Error (confusion) matrix | Map labels cross-tabulated against reference labels; expressed in area proportions for area estimation. |
| F1 / macro-F1 | F1 = 2 × precision × recall / (precision + recall), high only when both are good. Macro-F1 averages F1 over classes, exposing poor minor crops. |
| IoU / mIoU | Overlap between predicted and true areas divided by their union; mIoU averages it over classes. |
| Object F1, over- and under-segmentation | Field-boundary metrics: whole fields correctly delineated; one field split into several; several merged into one. |
| Overall accuracy | The share of samples (or area) labelled correctly; can look high when minor classes are poor. |
| Precision (user's accuracy) | Of everything labelled as a class, the share that really is. Low precision means commission error. |
| Probability sample | A sample where every location has a known, non-zero chance of selection. Required for unbiased area estimates. |
| Recall (producer's accuracy) | Of everything that really is a class, the share the model found. Low recall means omission error. |
| Reference data | Independent, high-quality labels from a probability sample, used only for accuracy and area, never for training. |
| Regression / ratio estimator | Area estimators combining a survey sample with the map as an auxiliary variable. |
| Small-area estimation | Methods giving reliable estimates for small units (such as municipalities) with few sample points each. |
| Standard error (SE) | The expected spread of an estimate across repeated samples. |
| Stratified random sampling / strata | Dividing the area into groups (here the map classes) and drawing random points within each. |

## Sources

### Embeddings and foundation models

- Feng, Z. et al. [TESSERA: Temporal Embeddings of Surface Spectra for Earth Representation and Analysis](https://arxiv.org/html/2506.20380v6). arXiv 2506.20380 (v6); CVPR 2026.
- [TESSERA v2: Scaling Pixel-wise Earth Foundation Models](https://huggingface.co/papers/2607.03949.md). arXiv 2607.03949 (2026).
- [ucam-eo/tessera on GitHub](https://github.com/ucam-eo/tessera) (weights, pipeline, licence); [geotessera on PyPI](https://pypi.org/project/geotessera/) and [docs](https://geotessera.readthedocs.io/en/latest/); [AWS Registry of Open Data](https://registry.opendata.aws/tessera/) and [AWS blog](https://aws.amazon.com/blogs/publicsector/tessera-global-earth-observation-embeddings-now-available-on-aws-open-data/).
- ESA. [Tessera AI model offers accessible way to view Earth](https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Tessera_AI_model_offers_accessible_way_to_view_Earth).
- Keshav, S. [Evaluating your downstream task with Tessera embeddings](https://svr-sk818-web.cl.cam.ac.uk/keshav/blog/posts/2026-09-09-evaluating-downstream-tasks-with-tessera-embeddings.html) (Sept 2026).
- Lisaius, M. et al. [Embedding-based Crop Type Classification in the Groundnut Basin of Senegal](https://arxiv.org/html/2601.16900v1).
- Google Earth Engine. [Satellite Embedding V1 dataset](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL) and [introduction tutorial](https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-01-introduction); Brown, C. F. et al. 2025, [AlphaEarth Foundations](https://arxiv.org/abs/2507.22291).
- Szwarcman, D. et al. [Prithvi-EO-2.0](https://arxiv.org/abs/2412.02732).
- Ai2. [OlmoEarth model family](https://allenai.org/blog/olmoearth-models) (Nov 2025).
- Butsko, C. et al. 2025. [Deploying Geospatial Foundation Models: Lessons from WorldCereal](https://arxiv.org/html/2508.00858).
- Ma et al. [Harvesting AlphaEarth](https://arxiv.org/abs/2601.00857v1); Shang et al. 2026, [Benchmarking Geospatial Foundation Models for Agriculture](https://arxiv.org/abs/2606.29664); Chang et al., [Generalizability of Foundation Models for Crop Type Mapping](https://arxiv.org/pdf/2409.09451.pdf); [CropNet](https://arxiv.org/pdf/2509.03497.pdf); Marsocci et al., [PANGAEA benchmark](https://arxiv.org/html/2412.04204v2).
- [Winter wheat and rotation mapping with AEF (ISPRS Annals 2026)](https://isprs-annals.copernicus.org/articles/XI-2-2026/865/2026/isprs-annals-XI-2-2026-865-2026.pdf); [National crop mapping in Morocco with AEF and FTW](https://arxiv.org/pdf/2611.12681).
- Model libraries: [TerraTorch](https://github.com/IBM/terratorch), [TorchGeo](https://github.com/microsoft/torchgeo).

### Field boundaries

- Robinson et al. 2026. [First global field boundary map at 10 m](https://arxiv.org/abs/2605.11055); [FTW Global data](https://source.coop/ftw/global-data); Kerner et al. [Fields of The World (AAAI 2025)](https://ojs.aaai.org/index.php/AAAI/article/view/35034); [FTW out-of-domain sensitivity](https://arxiv.org/html/2603.27101v1).

### Accuracy and area estimation

- Olofsson, P. et al. 2014. [Good practices for estimating area and assessing accuracy of land change](https://doi.org/10.1016/j.rse.2014.02.015). Remote Sensing of Environment 148, 42–57.
- [CEOS LPV Land Cover Accuracy and Area Estimation Protocol v1.1](https://lpvs.gsfc.nasa.gov/PDF/CEOS_WGCV_LPV_Land_Cover_protocol_Nov2025_V1.1.pdf) (Nov 2025).
- Further reading (cited from memory, not re-opened): Stehman 2014, International Journal of Remote Sensing 35, 4923–4939 (strata different from map classes); Stehman and Foody 2019, Remote Sensing of Environment 231; Roberts et al. 2017, Ecography 40 (cross-validation for structured data); Ploton et al. 2020, Nature Communications 11 (spatial validation); Song et al. 2021, Nature Sustainability 4 (sample-based soybean area in South America).

### Brazilian data sources and examples

- IBGE. [PAM: cereals, legumes and oilseeds](https://www.ibge.gov.br/en/statistics/economic/agriculture-forestry-and-fishing/16764-cereals-legumes-and-oilseeds-pam2.html).
- CONAB. [Mapeamento das áreas agrícolas](https://www.gov.br/pt-br/servicos/obter-informacoes-sobre-mapeamento-das-areas-agricolas).
- MapBiomas. [Agriculture and Forest Plantation Appendix, ATBD Collection 10](https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2025/08/Agriculture-and-Forest-Plantation-Appendix-ATBD-Collection-10-v2.pdf).
- Bolfe, E. L. et al. 2023. [Mapping agricultural intensification in the Brazilian savanna](https://www.alice.cnptia.embrapa.br/alice/handle/doc/1155214?locale=en). ISPRS Int. J. Geo-Inf. 12(7), 263.

### Deep learning for crop time series (classic papers, cited from memory)

- Pelletier et al. 2019, TempCNN, Remote Sensing 11; Rußwurm and Körner 2020, self-attention for raw optical time series, ISPRS JPRS 169; Sainte Fare Garnot and Landrieu 2021, U-TAE and PASTIS, ICCV; Tseng et al. 2023, Presto, arXiv 2304.14065.
