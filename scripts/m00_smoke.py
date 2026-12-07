from geotessera import GeoTesseraZarr

from places import MT_Sorriso_1

gt = GeoTesseraZarr()
print("Available years:", gt.years)

vec, status = gt.probe(MT_Sorriso_1.x, MT_Sorriso_1.y, year=2024)
print(status, vec.shape, vec[:8])
