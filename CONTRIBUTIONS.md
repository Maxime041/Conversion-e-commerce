# Contributions de l’équipe MaxMag

**Maxime Danino, Awadi Bedja et Gurvan Godin** ont réalisé ensemble chaque étape du projet de prédiction d’achat en ligne.

Les trois premiers jours, nous nous sommes réunis autour d’un seul ordinateur par journée. Le quatrième jour, nous avons utilisé deux ordinateurs tout en continuant à travailler à trois. Le nom associé à un commit Git ne suffit donc pas à identifier tous ceux qui ont participé au travail.

## Jour 1 — Exploration et préparation des données

Sur le **PC de Maxime Danino**, nous avons défini ce que nous cherchions à prédire pour chaque session de navigation, puis contrôlé la qualité des données et étudié les comportements associés à un achat. Après avoir séparé les données d’entraînement, de validation et de test, nous avons comparé une première régression logistique à un modèle qui prédit systématiquement l’absence d’achat.

[Cahier de TP du jour 1](notebooks/tp/TP_J1_A.ipynb) · [Tableau de qualité](outputs/J1/tableau_qualite.csv)

## Jour 2 — Comparaison des modèles et segmentation

Sur le **PC d’Awadi Bedja**, nous avons comparé plusieurs modèles de classification et retenu le Random Forest pour la suite du projet. Nous avons aussi regroupé les sessions en quatre profils avec K-means et étudié le taux d’achat de chaque profil.

[Cahier de TP du jour 2](notebooks/tp/TP_J2_A.ipynb) · [Comparaison des modèles](outputs/J2/tableau_comparatif.csv) · [Segments](outputs/J2/segments.csv)

## Jour 3 — Optimisation et réseau de neurones

Sur le **PC d’Awadi Bedja**, nous avons optimisé le Random Forest par validation croisée et fixé le seuil de décision à 0,63 pour maximiser le score F1. Nous avons ensuite évalué le modèle sur le jeu de test. Nous avons également entraîné un réseau de neurones et comparé ses résultats sur le jeu de validation à ceux du Random Forest et de la régression logistique.

[Cahier de TP du jour 3](notebooks/tp/TP_J3_A.ipynb) · [Comparaison des trois modèles](outputs/J3/comparaison_ml_dl.csv)

## Jour 4 — Application web et tests

Sur les **PC d’Awadi Bedja et de Gurvan Godin**, nous avons sauvegardé le modèle et relié l’interface Streamlit à une API FastAPI pour afficher la probabilité d’achat. Nous avons vérifié les prédictions, le rejet des requêtes invalides et le comportement de l’interface lorsque l’API est indisponible.

[Code de l’application](app/) · [Captures des essais](preuves_J4/) · [Résultats des tests automatisés](preuves_J4/pytest.txt)
