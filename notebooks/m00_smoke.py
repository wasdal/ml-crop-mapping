from geotessera import GeoTesseraZarr

gt = GeoTesseraZarr()
print("Available years:", gt.years)

vec, status = gt.probe(-55.71, -12.55, year=2024)
print(status, vec.shape, vec[:8])
