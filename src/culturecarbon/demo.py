"""Projet fictif de démonstration : cycle de 3 expositions dans 3 villes.
Toutes les quantités sont des hypothèses, à remplacer par les données réelles."""
from .model import Project


def demo_project() -> Project:
    p = Project("Cycle démo (hypothèses)")
    for i, (expo, elec) in enumerate([("Expo 1 Paris", "electricity_fr"), ("Expo 2 Londres", "electricity_eu"), ("Expo 3 New York", "electricity_eu")]):
        far = i == 2
        p.add(expo=expo, key="freight_air", quantity=2.5 * (5800 if far else 400), note="2,5 t d'oeuvres")
        p.add(expo=expo, key="flight_long" if far else "flight_short", quantity=8 * (5800 if far else 400) * 2, note="8 personnes A/R")
        p.add(expo=expo, key="hotel_night", quantity=8 * 6)
        p.add(expo=expo, key=elec, quantity=12000, note="2 mois de montage et exposition")
        p.add(expo=expo, key="wood", quantity=3000, note="scénographie", new_work=True)
        p.add(expo=expo, key="steel", quantity=600)
        p.add(expo=expo, key="paper_print", quantity=250, note="catalogue")
        p.add(expo=expo, key="meal_beef", quantity=150, note="vernissage")
        p.add(expo=expo, key="meal_chicken", quantity=250)
        p.add(expo=expo, key="meal_veg", quantity=100)
        p.add(expo=expo, key="commute_car", quantity=6 * 20 * 22 * 2, note="équipe, 2 mois")
        p.add(expo=expo, key="service_spend", quantity=40000, note="prestataires montage et régie")
    return p
