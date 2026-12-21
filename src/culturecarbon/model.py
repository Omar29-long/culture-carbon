"""Modèle de comptage carbone pour un cycle d'expositions."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path

import pandas as pd

FACTORS_PATH = Path(__file__).resolve().parents[2] / "data" / "factors.csv"


def load_factors(path: Path | str = FACTORS_PATH) -> pd.DataFrame:
    return pd.read_csv(path).set_index("key")


@dataclass(frozen=True)
class Activity:
    """Une ligne d'activité : quantité x facteur d'émission."""

    expo: str
    key: str
    quantity: float
    note: str = ""
    new_work: bool = False  # production nouvelle (comptée) vs prêt existant (non compté)


@dataclass
class Project:
    name: str
    activities: list[Activity] = field(default_factory=list)

    def add(self, **kwargs) -> "Project":
        self.activities.append(Activity(**kwargs))
        return self

    def copy(self) -> "Project":
        return Project(self.name, [replace(a) for a in self.activities])


def compute(project: Project, factors: pd.DataFrame | None = None) -> pd.DataFrame:
    """Retourne un DataFrame détaillé avec kgCO2e par ligne."""
    factors = load_factors() if factors is None else factors
    rows = []
    for a in project.activities:
        if a.key not in factors.index:
            raise KeyError(f"Facteur inconnu : {a.key}")
        f = factors.loc[a.key]
        rows.append(
            {
                "expo": a.expo,
                "categorie": f["category"],
                "poste": f["label"],
                "key": a.key,
                "quantite": a.quantity,
                "unite": f["unit"],
                "facteur": f["kgco2e_per_unit"],
                "kgco2e": a.quantity * f["kgco2e_per_unit"],
                "note": a.note,
                "statut_facteur": f["status"],
            }
        )
    return pd.DataFrame(rows)
