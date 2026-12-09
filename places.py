from lib.places import LandUse, LandUseClass, Place, _2DCoord


# Open-ocean test point: no TESSERA tiles, so no land use.
South_Atlantic = Place(
    name="South Atlantic",
    location=_2DCoord(-30.0, -15.0),
    abbrev="SA",
    description="A point in the South Atlantic Ocean"
)

# Land-cover sample points (see the table in lab-notebook.md)

MT_Soybean_Sorriso = LandUse(
    id="SOY_SRR",
    location=_2DCoord(-55.934477, -12.561961),
    classes=[LandUseClass.SOYBEAN],
    description="Soybean field around Sorriso, MT"
)

MT_Soybean_Lucas_do_Rio_Verde = LandUse(
    id="SOY_LRV",
    location=_2DCoord(-56.078483, -13.186248),
    classes=[LandUseClass.SOYBEAN],
    description="Soybean field around Lucas do Rio Verde, MT"
)

MT_Pasture_Sorriso_1 = LandUse(
    id="PAS_PS1",
    location=_2DCoord(-56.916063, -11.868423),
    classes=[LandUseClass.PASTURE],
    description="Pasture around Sorriso, MT"
)

MT_Pasture_Sorriso_2 = LandUse(
    id="PAS_PS2",
    location=_2DCoord(-55.717723, -12.760394),
    classes=[LandUseClass.PASTURE],
    description="Pasture point around Sorriso, MT"
)

MT_Forest_Alta_Floresta = LandUse(
    id="FOR_FAF",
    location=_2DCoord(-55.642879, -9.527715),
    classes=[LandUseClass.FOREST],
    description="Forest around Alta Floresta, MT"
)

MT_Forest_Sinop = LandUse(
    id="FOR_FS",
    location=_2DCoord(-55.683720, -11.906305),
    classes=[LandUseClass.FOREST],
    description="Forest near Sinop, MT"
)

MT_Savanna_Chapada_dos_Guimaraes = LandUse(
    id="SAV_SCG",
    location=_2DCoord(-55.770771, -15.418640),
    classes=[LandUseClass.SAVANNA],
    description="Natural savanna (cerrado) around Chapada dos Guimarães, MT"
)

MT_Sugarcane_Barra_do_Bugres = LandUse(
    id="SUG_SBB",
    location=_2DCoord(-57.250080, -15.055777),
    classes=[LandUseClass.SUGARCANE],
    description="Sugarcane field around Barra do Bugres, MT"
)

MT_Urban_Sorriso = LandUse(
    id="URB_US",
    location=_2DCoord(-55.735711, -12.539694),
    classes=[LandUseClass.URBAN],
    description="Urban area in Sorriso town, MT"
)

MT_Water_Represa_de_Manso = LandUse(
    id="WAT_WRM",
    location=_2DCoord(-55.649015, -14.828513),
    classes=[LandUseClass.WATER],
    description="Represa de Manso water reservoir, MT"
)
