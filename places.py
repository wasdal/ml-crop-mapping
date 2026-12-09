from lib.places import LandUse, LandUseClass, Place, _2DCoord


# Open-ocean test point: no TESSERA tiles, so no land use.
South_Atlantic = Place(
    name="South Atlantic",
    location=_2DCoord(-30.0, -15.0),
    abbrev="SA",
    description="A point in the South Atlantic Ocean"
)

# Land-cover sample points (see the table in notebook.md)

MT_Soybean_Sorriso = LandUse(
    Place(
        name="Sorriso Soybean Field",
        location=_2DCoord(-55.934477, -12.561961),
        abbrev="SRR",
        description="soybean field around Sorriso, MT"
    ),
    [LandUseClass.SOYBEAN],
)

MT_Soybean_Lucas_do_Rio_Verde = LandUse(
    Place(
        name="Soybean Lucas do Rio Verde",
        location=_2DCoord(-56.078483, -13.186248),
        abbrev="SLRV",
        description="soybean field around Lucas do Rio Verde, MT"
    ),
    [LandUseClass.SOYBEAN],
)

MT_Pasture_Sorriso_1 = LandUse(
    Place(
        name="Pasture Sorriso 1",
        location=_2DCoord(-56.916063, -11.868423),
        abbrev="PS1",
        description="pasture around Sorriso, MT"
    ),
    [LandUseClass.PASTURE],
)

MT_Pasture_Sorriso_2 = LandUse(
    Place(
        name="Pasture Sorriso 2",
        location=_2DCoord(-55.717723, -12.760394),
        abbrev="PS2",
        description="second pasture point around Sorriso, MT"
    ),
    [LandUseClass.PASTURE],
)

MT_Forest_Alta_Floresta = LandUse(
    Place(
        name="Forest Alta Floresta",
        location=_2DCoord(-55.642879, -9.527715),
        abbrev="FAF",
        description="forest around Alta Floresta, MT"
    ),
    [LandUseClass.FOREST],
)

MT_Forest_Sinop = LandUse(
    Place(
        name="Forest Sinop",
        location=_2DCoord(-55.683720, -11.906305),
        abbrev="FS",
        description="forest near Sinop, MT"
    ),
    [LandUseClass.FOREST],
)

MT_Savanna_Chapada_dos_Guimaraes = LandUse(
    Place(
        name="Savanna Chapada dos Guimarães",
        location=_2DCoord(-55.770771, -15.418640),
        abbrev="SCG",
        description="natural savanna (cerrado) around Chapada dos Guimarães, MT"
    ),
    [LandUseClass.SAVANNA],
)

MT_Sugarcane_Barra_do_Bugres = LandUse(
    Place(
        name="Sugarcane Barra do Bugres",
        location=_2DCoord(-57.250080, -15.055777),
        abbrev="SBB",
        description="sugarcane field around Barra do Bugres, MT"
    ),
    [LandUseClass.SUGARCANE],
)

MT_Urban_Sorriso = LandUse(
    Place(
        name="Urban Sorriso",
        location=_2DCoord(-55.735711, -12.539694),
        abbrev="US",
        description="urban area in Sorriso town, MT"
    ),
    [LandUseClass.URBAN],
)

MT_Water_Represa_de_Manso = LandUse(
    Place(
        name="Water Represa de Manso",
        location=_2DCoord(-55.649015, -14.828513),
        abbrev="WRM",
        description="Represa de Manso water reservoir, MT"
    ),
    [LandUseClass.WATER],
)
