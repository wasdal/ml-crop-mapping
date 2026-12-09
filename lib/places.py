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
    """Land-use classes used for the sample points (see lab-notebook.md)."""
    SOYBEAN = "Soybean"
    PASTURE = "Pasture"
    FOREST = "Forest"
    SAVANNA = "Natural savanna"
    SUGARCANE = "Sugarcane"
    URBAN = "Urban area"
    WATER = "Water"


@dataclass(frozen=True)
class LandUse:
    """A labelled sample point: a string id, where it is, the land-use
    classes it may belong to, and a description. More than one class means
    the label is uncertain or changes over time (e.g. pasture being
    converted to cropland)."""

    id: str  # short unique label, e.g. "FOR_FS"
    location: _2DCoord
    classes: Sequence[LandUseClass]  # stored as a tuple
    description: str

    def __post_init__(self):
        if not self.classes:
            raise ValueError("LandUse needs at least one class")
        # Frozen dataclass: tidy fields with object.__setattr__.
        object.__setattr__(self, "classes", tuple(self.classes))

    @property
    def abbrev(self):
        """Same as id; kept so code written for Place (place.abbrev) still works."""
        return self.id

    @property
    def x(self):
        return self.location.x

    @property
    def y(self):
        return self.location.y

    @property
    def coords(self):
        """(lon, lat) tuple, e.g. for probe(*land_use.coords, year)."""
        return (self.x, self.y)

    def __str__(self):
        names = ", ".join(c.value for c in self.classes)
        return f"{self.id} located at {self.location}: {names} ({self.description})"
