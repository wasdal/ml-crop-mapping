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

    @property
    def coords(self):
        """(lon, lat) tuple, e.g. for probe(*place.coords, year)."""
        return (self.x, self.y)

    @property
    def abbrev(self):
        """Initials of the name's capitalised words and numbers, e.g.
        'Soybean Lucas do Rio Verde' -> 'SLRV', 'MT Sorriso 1' -> 'MS1'."""
        return "".join(w[0] for w in self.name.split() if w[0].isupper() or w[0].isdigit())

    def __str__(self):
        return f"{self.name} located at {self.location}: {self.description}"

