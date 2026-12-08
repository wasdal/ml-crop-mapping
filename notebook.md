# TESSERA lab notebook

## Insights

- Rivers, lakes and reservoirs inside a land tile get an ordinary 128-number embedding. Those embeddings form their own very distinct cluster, which makes water easy to separate.

  The difference is in coverage. Embeddings are produced only for land, so tiles over open ocean simply don't exist. Along with each tile, geotessera also ships a landmask GeoTIFF. It mainly carries the tile's projection and georeferencing, and it marks which pixels count as land.


## Sample points

| Class | Location | Lon | Lat | `places.py` name |
|---|---|---|---|---|
| Soybean | Around Sorriso | -55.934477 | -12.561961 | `MT_Soybean_Sorriso` |
| Soybean | Around Lucas do Rio Verde | -56.078483 | -13.186248 | `MT_Soybean_Lucas_do_Rio_Verde` |
| Pasture | Around Sorriso | -56.916063 | -11.868423 | `MT_Pasture_Sorriso` |
| Forest | Around Alta Floresta | -55.642879 | -9.527715 | `MT_Forest_Alta_Floresta` |
| Natural savanna | Around Chapada dos Guimarães | -55.770771 | -15.418640 | `MT_Savanna_Chapada_dos_Guimaraes` |
| Water reservoir | Represa de Manso | -55.649015 | -14.828513 | `MT_Water_Represa_de_Manso` |
