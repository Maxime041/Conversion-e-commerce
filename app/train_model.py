"""
Entraînement et sérialisation du modèle de production (Jour 4, activité 4.1).

Usage (depuis le dossier app/, environnement activé) :
    python train_model.py
Produit :
    models/model.joblib   le Pipeline COMPLET (préparation + modèle) : l'API lui donne des données BRUTES
    models/model.json     la fiche du modèle (version, données, métriques de test, seuil...)
"""

from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from api.features import CAT, NUM_LOG, NUM_STD, RAW_COLUMNS, ajouter_variables

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in [HERE, *HERE.parents] if (p / "data" / "processed").is_dir())
DATA = ROOT / "data" / "processed"
MODELS = HERE / "models"
SEED = 42
MODEL_VERSION = "1.0.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def main() -> None:
    # TODO 4.1.a — Charger les données du projet avec un chemin relatif à DATA.
    fichier = DATA / "projet_A" / "online_shoppers_intention.csv"
    df = pd.read_csv(fichier)
    df = pd.read_csv(fichier)
    X = df[RAW_COLUMNS]
    y = df["Revenue"].astype(int)
    print(f"Données : {fichier.name} | X {X.shape} | taux d'achat {y.mean():.3f}")

    # TODO 4.1.b — Reproduire EXACTEMENT le découpage du J3 (développement / test).
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=0.25, stratify=y_temp, random_state=SEED
    )
    X_dev = pd.concat([X_train, X_val])
    y_dev = pd.concat([y_train, y_val])
    print(f"Développement {len(X_dev)} | test {len(X_test)}")

    # TODO 4.1.c — Construire le Pipeline COMPLET avec le modèle optimisé du J3 (et choisir le seuil hors-échantillon).
    preparation = ColumnTransformer(
        [
            (
                "log_num",
                Pipeline(
                    [
                        (
                            "log",
                            FunctionTransformer(
                                np.log1p, feature_names_out="one-to-one"
                            ),
                        ),
                        ("scale", StandardScaler()),
                    ]
                ),
                NUM_LOG,
            ),
            ("num", StandardScaler(), NUM_STD),
            (
                "cat",
                OneHotEncoder(
                    handle_unknown="ignore", min_frequency=20, sparse_output=False
                ),
                CAT,
            ),
        ]
    )
    modele = Pipeline(
        [
            ("variables", FunctionTransformer(ajouter_variables)),
            ("prep", preparation),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=200,
                    max_depth=12,
                    min_samples_leaf=10,
                    max_features=0.5,
                    class_weight="balanced_subsample",
                    n_jobs=-1,
                    random_state=SEED,
                ),
            ),
        ]
    )

    # Seuil : maximum du F1 sur les probabilités HORS-ÉCHANTILLON de X_dev
    cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
    oof = cross_val_predict(
        modele, X_dev, y_dev, cv=cv, method="predict_proba", n_jobs=-1
    )[:, 1]
    seuils = np.round(np.linspace(0.05, 0.95, 91), 2)
    f1s = [f1_score(y_dev, (oof >= s).astype(int)) for s in seuils]
    seuil = float(seuils[int(np.argmax(f1s))])
    print("Seuil retenu (max F1 hors-échantillon) :", seuil)

    # TODO 4.1.d — Entraîner sur le jeu de développement et évaluer UNE fois sur le test.
    modele.fit(X_dev, y_dev)
    proba_test = modele.predict_proba(X_test)[:, 1]
    pred_test = (proba_test >= seuil).astype(int)
    metriques = {
        "accuracy": round(float(accuracy_score(y_test, pred_test)), 4),
        "precision": round(float(precision_score(y_test, pred_test)), 4),
        "recall": round(float(recall_score(y_test, pred_test)), 4),
        "f1": round(float(f1_score(y_test, pred_test)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, proba_test)), 4),
    }
    print("Métriques de test :", metriques)

    # TODO 4.1.e — Sérialiser le Pipeline dans models/model.joblib et écrire la fiche models/model.json.
    MODELS.mkdir(exist_ok=True)
    joblib.dump(modele, MODELS / "model.joblib", compress=3)

    fiche = {
        "model_name": "conversion-session-random-forest",
        "model_version": MODEL_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python_version": platform.python_version(),
        "sklearn_version": sklearn.__version__,
        "random_state": SEED,
        "training_data": fichier.relative_to(ROOT).as_posix(),
        "training_data_sha256": sha256(fichier),
        "features": RAW_COLUMNS,
        "target": "Revenue (1 = la session se termine par un achat)",
        "hyperparameters": {
            "n_estimators": 200,
            "max_depth": 12,
            "min_samples_leaf": 10,
            "max_features": 0.5,
            "class_weight": "balanced_subsample",
        },
        "decision_threshold": seuil,
        "threshold_rule": "maximum du F1 sur les probabilités hors-échantillon du jeu de développement",
        "months_seen_in_training": sorted(X_dev["Month"].unique().tolist()),
        "test_metrics": metriques,
        "limits": [
            "Probabilité estimée, pas une certitude ; probabilités surestimées (classes pondérées).",
            "Janvier et avril absents des données : prédiction moins fiable pour ces mois.",
            "Variables mesurées sur la session complète : en début de visite, elles seraient partielles.",
            "Une seule année de données : risque de dérive saisonnière.",
        ],
    }
    (MODELS / "model.json").write_text(
        json.dumps(fiche, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("Modèle et fiche écrits dans", MODELS)


if __name__ == "__main__":
    main()
