# Zarr in Brief

*A short reference for the TESSERA learning path (second-season corn mapping).*

## What it is

Zarr is an open format for storing large N-dimensional arrays, such as image stacks, time series and embedding cubes. It splits an array into **chunks** that are compressed and saved as separate objects, and keeps the shape, data type, chunk layout and attributes in small JSON metadata files. A Zarr "file" is really a directory on disk, or a set of keys in a cloud bucket.

## Why it matters for geospatial work

- **Cloud-native:** you read only the chunks you need, straight from S3, GCS or HTTP, without downloading the whole dataset.
- **Parallel:** many workers can read or write different chunks at the same time. It works well with Dask and Xarray.
- **Flexible compression:** you choose the codec (Blosc, Zstd, LZ4 and others) separately for each array.
- **Hierarchical:** groups hold many arrays with their attributes, much like HDF5/NetCDF, but without one monolithic file.

## Versions

- **Zarr v2** is the older, widely deployed format.
- **Zarr v3** (spec finalized in 2023) standardizes the format across languages. It adds a **codec pipeline** and a **sharding codec**, which packs many small chunks into one stored object so you avoid millions of tiny files. Zarr-Python 3.0 (January 2025) brought full v3 and sharding support to Python.
- **GeoZarr** is a convention for adding CRS and georeferencing metadata on top of Zarr. It is being developed by an OGC Standards Working Group and is still a draft, not a finished standard. Large producers such as the Copernicus EOPF (Sentinel) program are already adopting it.

## Limitations

- **Georeferencing is not native yet.** GeoTIFF/COG is still more universal in GIS tools like QGIS.
- **Small-file overhead:** without sharding, many small chunks are slow to list and copy.
- **Chunk shape decides performance.** Chunks built for spatial reads are slow for long time-series reads at one pixel, and the reverse is also true. Pick the chunk shape for your main access pattern.
- **Concurrent writes** to the same chunk need coordination.

## Compared with NPY (for TESSERA)

| | NPY | Zarr |
|---|---|---|
| Structure | One array in one file | Chunked array (or group of arrays) |
| Compression | None | Per-array codec |
| Loading | Load the whole file | Lazy, read only the chunks you need |
| Cloud access | Download first | Stream directly from object storage |
| Parallel I/O | Limited | Native, chunk by chunk |

For TESSERA, the NPY embedding tiles are fine for local, per-tile work, such as early exercises and training a classifier on a few tiles. Zarr fits better for the capstone, when you mosaic a whole state such as Mato Grosso and want to stream subsets or process them in parallel with Dask/Xarray.

## Bottom line

Zarr is the go-to format for large, analysis-ready array data in the cloud. Use it for intermediate cubes and state-wide processing. Export final maps to **COG** when they need to open in GIS software.

## Sources

- [Zarr-Python 3 release (zarr.dev blog)](https://zarr.dev/blog/zarr-python-3-release/)
- [GeoZarr specification draft](https://zarr.dev/geozarr-spec/documents/standard/template/geozarr-spec.html)
- [OGC forms GeoZarr Standards Working Group](https://www.ogc.org/announcement/ogc-forms-new-geozarr-standards-working-group-to-establish-a-zarr-encoding-for-geospatial-data/)
- [Copernicus EOPF data model, technical deep dive](https://explorer.eopf.copernicus.eu/datamodel/technical-deep-dive)
