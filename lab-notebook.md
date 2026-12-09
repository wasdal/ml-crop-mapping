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

One pixel per point, 10 points, 2017–2025, plus one 5×5 block. Numbers and details are in the notebook.

- **Class beats distance**: same-class points hundreds of km apart match better than nearby points of different classes.
- **Soybean and forest are consistent; pasture isn't**: pasture covers very different surfaces and will need many samples.
- **Crops look alike**: sugarcane resembles soybean, so crop vs crop (corn vs soy) will be the hard part.
- **Water and urban are the most distinct classes.**
- **Similarity levels shift between years**: compare within a year, not against one fixed threshold. A cosine similarity score only means something next to other scores from the same year. One pair of points can score quite differently from year to year even though neither point has changed.
- **PAS_PS1 looks like it's changing**: it drifts toward cropland (possible conversion, unconfirmed). Check imagery before using it as a pasture reference.
- **Most points are stable over eight years, some less so**: forest, urban, sugarcane and savanna points drift more than the rest (causes unconfirmed), so labels may need checking per year.
- **Pixels inside a field are almost identical**: away from edges one pixel stands in for its field, and averaging a small patch makes a slightly misplaced point matter less (tested on one soybean field only).
