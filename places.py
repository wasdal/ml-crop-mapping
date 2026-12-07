class _2DCoord:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"({self.x}, {self.y})"

class Place:
    def __init__(self, name, location: _2DCoord, description):
        self.name = name
        self.location = location
        self.description = description

    @property
    def x(self):
        return self.location.x

    @property
    def y(self):
        return self.location.y

    def __str__(self):
        return f"{self.name} located at {self.location}: {self.description}"

MT_Sorriso_1 = Place(
    name="MT Sorriso 1",
    location=_2DCoord(-55.71, -12.55),
    description="soybean/corn point in MT Sorriso, Brazil"
)