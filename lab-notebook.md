# TESSERA lab notebook

## Sample points

| # | Class | Location | Lon | Lat | `id` | `places.py` name |
|---|---|---|---|---|---|---|
| 1 | Soybean | Around Sorriso | -55.934477 | -12.561961 | `SOY_SRR` | `MT_Soybean_Sorriso` |
| 2 | Soybean | Around Lucas do Rio Verde | -56.078483 | -13.186248 | `SOY_LRV` | `MT_Soybean_Lucas_do_Rio_Verde` |
| 3 | Pasture | Around Sorriso | -56.916063 | -11.868423 | `PAS_PS1` | `MT_Pasture_Sorriso_1` |
| 4 | Pasture | Around Sorriso | -55.717723 | -12.760394 | `PAS_PS2` | `MT_Pasture_Sorriso_2` |
| 5 | Forest | Around Alta Floresta | -55.642879 | -9.527715 | `FOR_FAF` | `MT_Forest_Alta_Floresta` |
| 6 | Forest | Around Sinop | -55.683720 | -11.906305 | `FOR_FS` | `MT_Forest_Sinop` |
| 7 | Natural savanna | Around Chapada dos Guimarães | -55.770771 | -15.418640 | `SAV_SCG` | `MT_Savanna_Chapada_dos_Guimaraes` |
| 8 | Sugarcane | Around Barra do Bugres | -57.250080 | -15.055777 | `SUG_SBB` | `MT_Sugarcane_Barra_do_Bugres` |
| 9 | Urban area | Sorriso town | -55.735711 | -12.539694 | `URB_US` | `MT_Urban_Sorriso` |
| 10 | Water reservoir | Represa de Manso | -55.649015 | -14.828513 | `WAT_WRM` | `MT_Water_Represa_de_Manso` |

## Insights

- Rivers, lakes and reservoirs inside a land tile get an ordinary 128-number embedding. Those embeddings form their own very distinct cluster, which makes water easy to separate.

  The difference is in coverage. Embeddings are produced only for land, so tiles over open ocean simply don't exist. Along with each tile, geotessera also ships a landmask GeoTIFF. It mainly carries the tile's projection and georeferencing, and it marks which pixels count as land.

### Module 1: single-pixel cosine similarity (`notebooks/m01_similarity.ipynb`)

Cell 4 holds the yearly similarity matrices for 2017–2025 for 10 points; cell 5 compares each point's 2022 and 2025 embeddings. Every number comes from a single 10 m pixel per place, so one field's quirks (edges, a cloud-affected year, a misplaced point) can move it noticeably.

- **Class beats distance** *(cell 4)*. The two forest points (FOR_FAF, FOR_FS) are ~265 km apart, yet they are the second most similar pair every year (0.73–0.92). Points of different classes that sit close together score much lower: Urban Sorriso vs Soybean Sorriso (~22 km) 0.40–0.51, Pasture Sorriso 2 vs Soybean Sorriso (~30 km) 0.61–0.75. Embeddings follow land cover, not location.
- **Soybean and forest form tight pairs; pasture doesn't** *(cell 4)*. SOY_SRR–SOY_LRV (0.84–0.97) and FOR_FAF–FOR_FS (0.73–0.92) are each other's nearest neighbour in every year. The two pasture points are only 0.34–0.65 to each other, and neither has the other as nearest neighbour in any year. "Pasture" covers very different surfaces (managed, degraded, cerrado-like), so it will need many samples.
- **Sugarcane looks like soybean** *(cell 4)*. SUG_SBB's nearest neighbour is always a soybean point, and SOY_LRV–SUG_SBB (0.72–0.86) is the third most similar pair overall, despite the ~250 km gap. Croplands share a signature, so crop-vs-crop (e.g. corn vs soy in the capstone) will be the hard part, not crop vs natural cover.
- **Water and urban stand apart** *(cell 4)*. The reservoir point (WAT_WRM) scores only 0.16–0.43 against every other point, and is the lowest match for every point in every year (one exception: in 2017 PAS_PS2 scores 0.43 with WAT_WRM but lower with FOR_FAF and PAS_PS1). Urban Sorriso (URB_US) is the next most distinct (0.33–0.56 against all land points).
- **Absolute values shift between years** *(cell 4)*. The soybean pair peaks in 2020–2022 (0.95–0.97) and drops to ~0.84 in 2017 and 2025; the forest pair climbs from 0.73 (2017) to 0.92 (2024). Compare similarities within a year rather than applying one fixed threshold across years.
- **Pasture Sorriso 1 (PAS_PS1) looks like it's changing** *(cells 4 and 5)*. Its nearest neighbour moves from forest (2017–18) to savanna (2019–21) to cropland (2022–25), and PAS_PS1–SOY_SRR climbs from 0.47 (2017) to 0.69 (2024). It is also the only unstable point (2022 vs 2025: 0.62; all others ≥ 0.87). That fits clearing followed by conversion to cropland, but it's unconfirmed; check imagery before using PAS_PS1 as a pasture reference.
- **Most points are stable across years** *(cell 5)*. SOY_LRV, PAS_PS2, WAT_WRM and URB_US score 0.95–0.97 between 2022 and 2025; SAV_SCG, FOR_FS and SUG_SBB 0.90–0.92. SOY_SRR (0.87) and FOR_FAF (0.88) change a bit more, possibly from crop rotation or forest disturbance (unconfirmed).
