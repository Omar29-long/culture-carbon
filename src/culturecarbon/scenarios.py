"""Leviers de réduction et comparaison de scénarios."""
from __future__ import annotations

from dataclasses import dataclass, replace

import pandas as pd

from .model import Activity, Project, compute


@dataclass(frozen=True)
class Levers:
    sea_share: float = 0.0          # part du fret aérien basculée en maritime (0 à 1)
    train_share: float = 0.0        # part des vols courts basculée en train (0 à 1)
    reuse_rate: float = 0.0         # part de scénographie réemployée aux expos 2 et suivantes
    veg_share: float = 0.0          # part des repas boeuf/volaille remplacée par du végétarien
    local_commute_share: float = 0.0  # part du commuting voiture basculée en transport en commun


def _check(levers: Levers) -> None:
    for name, v in levers.__dict__.items():
        if not 0 <= v <= 1:
            raise ValueError(f"{name} doit être entre 0 et 1 (reçu {v})")


def apply_levers(project: Project, levers: Levers, expo_order: list[str] | None = None) -> Project:
    """Construit un nouveau projet où les leviers sont appliqués."""
    _check(levers)
    order = expo_order or list(dict.fromkeys(a.expo for a in project.activities))
    out: list[Activity] = []
    for a in project.activities:
        k, q = a.key, a.quantity
        if k == "freight_air" and levers.sea_share:
            out.append(replace(a, quantity=q * (1 - levers.sea_share)))
            out.append(replace(a, key="freight_sea", quantity=q * levers.sea_share, note="levier : bascule maritime"))
        elif k == "flight_short" and levers.train_share:
            out.append(replace(a, quantity=q * (1 - levers.train_share)))
            out.append(replace(a, key="train", quantity=q * levers.train_share, note="levier : bascule train"))
        elif k in ("wood", "steel", "aluminium") and order.index(a.expo) > 0 and levers.reuse_rate:
            out.append(replace(a, quantity=q * (1 - levers.reuse_rate), note="levier : réemploi"))
        elif k in ("meal_beef", "meal_chicken") and levers.veg_share:
            out.append(replace(a, quantity=q * (1 - levers.veg_share)))
            out.append(replace(a, key="meal_veg", quantity=q * levers.veg_share, note="levier : menu végétarien"))
        elif k == "commute_car" and levers.local_commute_share:
            out.append(replace(a, quantity=q * (1 - levers.local_commute_share)))
            out.append(replace(a, key="commute_transit", quantity=q * levers.local_commute_share, note="levier : transport en commun"))
        else:
            out.append(a)
    return Project(project.name + " (scénario)", out)


def compare(project: Project, levers: Levers, factors=None, include_commuting: bool = True) -> pd.DataFrame:
    """Compare base vs scénario, par catégorie, en tCO2e."""
    base = compute(project, factors)
    scen = compute(apply_levers(project, levers), factors)
    if not include_commuting:
        base, scen = (d[d.categorie != "commuting"] for d in (base, scen))
    b = base.groupby("categorie").kgco2e.sum() / 1000
    s = scen.groupby("categorie").kgco2e.sum() / 1000
    df = pd.concat({"base_t": b, "scenario_t": s}, axis=1).fillna(0)
    df["gain_t"] = df.base_t - df.scenario_t
    df.loc["TOTAL"] = df.sum()
    return df.round(2)
