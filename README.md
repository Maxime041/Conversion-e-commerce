# Kit projet A — AI-Powered Digital Marketing & Conversion Prediction

![alt text](preuves_J4/4.4_accueil_1.png)

## Objectif
Estimer, pour une session de navigation, la probabilité qu'elle se termine par un achat (`Revenue`),
afin de cibler les sessions à relancer (offre, chat, rappel panier).
Modèle : Random Forest optimisé (J3), servi par une API FastAPI et une interface Streamlit.

## Limites
- Probabilité estimée, pas une certitude ; probabilités surestimées (classes pondérées).
- Janvier et avril absents des données d'entraînement : prédiction moins fiable (avertissement renvoyé).
- Données d'un seul site sur une année : à réentraîner si le trafic ou le catalogue change.

## Structure du dépôt
```text
├── data/processed/projet_A/   données (online_shoppers_intention.csv)
├── notebooks/tp/              cahiers TP J1 à J3
├── outputs/                   figures et tableaux produits par les cahiers
├── preuves_J4/                captures /docs, WebApp, sortie pytest
├── app/
│   ├── train_model.py         entraînement -> models/model.joblib + model.json
│   ├── api/                   FastAPI : features.py, schemas.py (contrat), main.py (/health, /predict)
│   ├── webapp/app.py          interface Streamlit (appelle l'API)
│   ├── tests/                 tests pytest (API + interface)
│   └── exemple.json           requête d'exemple
├── requirements.txt
└── CONTRIBUTIONS.md
```

## Installation (Python 3.11)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
(Linux/macOS : `python3.11 -m venv .venv && source .venv/bin/activate`)

## Commandes, dans l'ordre (depuis `app/`, environnement activé)
```powershell
cd app
python train_model.py              # 1. entraîne et sauvegarde models/model.joblib + model.json
uvicorn api.main:app --reload      # 2. API (terminal 1) : http://127.0.0.1:8000/docs
streamlit run webapp/app.py        # 3. WebApp (terminal 2) : http://localhost:8501
pytest -q                          # 4. tests : 11 passed
```

## Exemple de requête
```powershell
curl.exe -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d "@exemple.json"
```
(Sous PowerShell, utiliser `curl.exe` : `curl` seul est un alias d'`Invoke-WebRequest`.)

Réponse réelle :
```json
{"purchase_probability":0.7897,"predicted_purchase":true,"decision_threshold":0.63,"model_version":"1.0.0","warnings":[]}
```
Une requête invalide (valeur hors bornes, champ manquant ou en trop) renvoie **422** avec le champ en cause.

## Performances sur le jeu de test (2 466 sessions, jamais vues)
| Accuracy | Precision | Recall | F1 | ROC AUC |
|---|---|---|---|---|
| 0.892 | 0.635 | 0.709 | 0.670 | 0.930 |

Seuil de décision : **0.63** (maximum du F1 sur les probabilités hors échantillon du jeu de développement).

## Captures d'écran

### API - recette manuelle dans /docs (4.3.b)
**Requête valide : 200**, probabilité 0.7897, achat prédit (seuil 0.63).
![Requête valide](preuves_J4/4.3.b_1_valide_200.png)

**Valeur hors bornes : 422** (`BounceRates` = 1.5 > 1).
![Hors bornes](preuves_J4/4.3.b_2_hors_bornes_422.png)

**Champ manquant : 422** (`PageValues` absent).
![Champ manquant](preuves_J4/4.3.b_3_champ_manquant_422.png)

**Champ en trop : 422** (la cible `Revenue` est refusée).
![Champ en trop](preuves_J4/4.3.b_4_champ_en_trop_422.png)

### Interface Streamlit (4.4)
**Accueil** : pastille d'état de l'API, scores du modèle sur le test, limites affichées en permanence.
![Accueil](preuves_J4/4.4_accueil.png)

**Prédiction** : 79.0 %, « Achat probable ».
![Prédiction](preuves_J4/4.4.b_prediction.png)

**Mois inconnu du modèle (Jan)** : un avertissement s'affiche.
![Avertissement Jan](preuves_J4/4.4.b_avertissement_jan.png)

**API arrêtée** : message clair, l'interface ne plante pas.
![API arrêtée](preuves_J4/4.4.c_api_arretee.png)

### Tests (4.5)
`pytest -q` : **11 passed** (sortie complète dans [preuves_J4/pytest.txt](preuves_J4/pytest.txt)).

## Auteurs
Équipe MaxMag : Maxime Danino, Awadi Bedja, Gurvan Godin.