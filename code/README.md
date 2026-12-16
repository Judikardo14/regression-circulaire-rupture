# Code

- `src/circ_rupture/` : modèle de régression circulaire avec rupture et outils d’inférence.
- `simulations/` : scripts d’estimation, d’étude de l’estimateur, de loi nulle, de niveau et de puissance du test, de comparaison de modèles et d’application à Parakou.
- `vent/` : préparation des directions journalières et analyse corrigée des fichiers ERA5 horaires.
- `tests/` : tests pytest du modèle et de la préparation des données de vent.

Depuis la racine du dépôt :

```bash
python -m pip install -r code/requirements.txt
PYTHONPATH=code/src python -m pytest -q code/tests
```

Les scripts qui lisent des données journalières attendent un CSV avec au minimum les colonnes `date` et `direction_deg`, selon le script. Les fichiers ERA5 bruts ne sont pas versionnés.
