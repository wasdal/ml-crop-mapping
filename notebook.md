# TESSERA lab notebook

- Rivers, lakes and reservoirs inside a land tile get an ordinary 128-number embedding. Those embeddings form their own very distinct cluster, which makes water easy to separate.

  The difference is in coverage. Embeddings are produced only for land, so tiles over open ocean simply don't exist. Along with each tile, geotessera also ships a landmask GeoTIFF. It mainly carries the tile's projection and georeferencing, and it marks which pixels count as land.