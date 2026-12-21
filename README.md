# culturecarbon

Comptage carbone et comparaison de scénarios pour un cycle d'expositions (plusieurs villes).
Prototype open source, complémentaire du calculateur gratuit de la Gallery Climate Coalition (GCC).

## Pourquoi
Les outils sectoriels existants couvrent surtout transport, énergie et matériaux. Ce projet ajoute un périmètre scope 3 élargi
(alimentation, commuting, prestataires) et surtout la **comparaison de scénarios** (fret maritime vs aérien, réemploi de scénographie, menus, trains)
sur un **cycle** de plusieurs expos.

## Périmètre
- Œuvres prêtées : seul leur mouvement est compté. Productions nouvelles : matériaux comptés (évite le double comptage).
- Commuting : inclus ou exclu du total via une case à cocher (GCC l'exclut de son rapport final).

## Lancer
```bash
pip install -r requirements.txt
streamlit run app.py
pytest
```

## Déploiement gratuit
Pousser sur GitHub puis déployer sur Streamlit Community Cloud (fichier principal : `app.py`).

## Limites importantes
- `data/factors.csv` contient des **ordres de grandeur** (statut `A_VERIFIER`) à remplacer par les valeurs officielles
  (ADEME Base Empreinte, DEFRA, GCC) avant tout usage réel.
- Les quantités de la démo sont fictives.
