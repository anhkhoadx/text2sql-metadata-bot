from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import yaml

@dataclass(frozen=True)
class Catalog:
    models: list[dict]
    metrics: list[dict]
    joins: list[dict]

def _load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))

def load_catalog(base_dir: str | None = None) -> Catalog:
    root = Path(base_dir or Path(__file__).resolve().parents[1])
    cat_dir = root / "catalog"
    models = _load_yaml(cat_dir / "models.yml")["models"]
    metrics = _load_yaml(cat_dir / "metrics.yml")["metrics"]
    joins = _load_yaml(cat_dir / "joins.yml")["joins"]
    return Catalog(models=models, metrics=metrics, joins=joins)
