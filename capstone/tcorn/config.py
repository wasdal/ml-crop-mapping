from dataclasses import dataclass, field
from pathlib import Path
import yaml


@dataclass
class Config:
    state_uf: str
    state_ibge_code: int
    year: int
    boundary_file: str
    workdir: str
    tile_deg: float = 0.1
    classes: dict = field(default_factory=dict)
    target_class: int = 1
    n_workers: int = 4

    @property
    def root(self) -> Path:
        p = Path(self.workdir)
        p.mkdir(parents=True, exist_ok=True)
        return p


def load(path: str) -> Config:
    with open(path) as f:
        raw = yaml.safe_load(f)
    raw["classes"] = {int(k): v for k, v in raw.get("classes", {}).items()}
    return Config(**raw)
