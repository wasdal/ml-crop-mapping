from geotessera import GeoTesseraZarr

from places import *


gt = GeoTesseraZarr()
print("")
print(f"Dataset: {gt.dataset}\n",)
print(f"Available years: {gt.years}\n")

year = 2024

vec, status = gt.probe(MT_Sorriso_1.x, MT_Sorriso_1.y, year=year)
print(f"{MT_Sorriso_1.name}: {status}, {vec.shape}, {vec[:8]}\n")

vec, status = gt.probe(MT_Lago_de_Manso.x, MT_Lago_de_Manso.y, year=year)
print(f"{MT_Lago_de_Manso.name}: {status}, {vec.shape}, {vec[:8]}\n")

vec, status = gt.probe(South_Atlantic.x, South_Atlantic.y, year=year)
print(f"{South_Atlantic.name}: {status}, {vec.shape if vec is not None else 'N/A'}, {vec[:8] if vec is not None else 'N/A'}\n")
