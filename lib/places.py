from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class _2DCoord:
    x: float  # lon
    y: float  # lat

    def __str__(self):
        return f"({self.x}, {self.y})"

class Place:
    def __init__(self, name, location: _2DCoord, abbrev: str, description = None):
        self._name = name
        self._location = location
        self._abbrev = abbrev
        self._description = description

    @property
    def name(self):
        return self._name

    @property
    def location(self):
        return self._location

    @property
    def description(self):
        return self._description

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
        """Short label given at creation, e.g. 'SLRV' for 'Soybean Lucas do Rio Verde'."""
        return self._abbrev

    def __str__(self):
        return f"{self.name} located at {self.location}: {self.description}"


class LandUseClass(Enum):
    """Land-use classes used for the sample points (see notebook.md)."""
    SOYBEAN = "Soybean"
    PASTURE = "Pasture"
    FOREST = "Forest"
    SAVANNA = "Natural savanna"
    SUGARCANE = "Sugarcane"
    URBAN = "Urban area"
    WATER = "Water"


@dataclass(frozen=True)
class LandUse:
    """A place plus the land-use classes it may belong to. More than one
    class means the label is uncertain or changes over time (e.g. pasture
    being converted to cropland)."""

    place: Place
    classes: Sequence[LandUseClass]  # stored as a tuple, see __post_init__

    def __post_init__(self):
        if not self.classes:
            raise ValueError("LandUse needs at least one class")
        # Accept a list from callers, store an immutable tuple.
        object.__setattr__(self, "classes", tuple(self.classes))

    # Pass-throughs so a LandUse can be used wherever a Place was,
    # e.g. probe(*land_use.coords, year) or land_use.abbrev in labels.
    @property
    def name(self):
        return self.place.name

    @property
    def x(self):
        return self.place.x

    @property
    def y(self):
        return self.place.y

    @property
    def coords(self):
        return self.place.coords

    @property
    def abbrev(self):
        """First 3 letters of the first class + '_' + the place's initials,
        e.g. FOREST + 'Forest Sinop' -> 'FOR_FS'."""
        return f"{self.classes[0].name[:3]}_{self.place.abbrev}"

    def __str__(self):
        names = ", ".join(c.value for c in self.classes)
        return f"{self.place.name}: {names}"
