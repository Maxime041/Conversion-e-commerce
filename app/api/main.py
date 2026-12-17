"""
API REST de prédiction — Jour 4, activités 4.2 et 4.3.

Lancement (depuis le dossier app/, après python train_model.py) :
    uvicorn api.main:app --reload
Documentation interactive : http://127.0.0.1:8000/docs
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from .schemas import PredictionInput, PredictionOutput

BASE = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE / "models" / "model.joblib"
META_PATH = BASE / "models" / "model.json"

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s — %(message)s"
)
log = logging.getLogger("api")

app = FastAPI(
    title="API — probabilité d'achat d'une session (projet A)", version="1.0.0"
)

# Le modèle est chargé UNE fois au démarrage ; s'il est absent, l'API démarre quand même (/health le signale).
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
meta = (
    json.loads(META_PATH.read_text(encoding="utf-8"))
    if META_PATH.exists()
    else {"model_version": "absent"}
)


@app.get("/health")
def health() -> dict:
    """Fourni : état du service."""
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "model_version": meta.get("model_version"),
    }


# TODO 4.3.a — Gestion des erreurs : 503 si le modèle est absent, 400 pour une règle métier,
#              gestionnaire global qui renvoie un 500 générique et journalise la trace côté serveur.
def modele_disponible() -> None:
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Modèle non chargé : lancez d'abord python train_model.py depuis app/",
        )


@app.exception_handler(Exception)
async def erreur_interne(request: Request, exc: Exception) -> JSONResponse:
    log.exception("Erreur non gérée sur %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Erreur interne du serveur. Réessayez plus tard."},
    )


@app.post("/predict", response_model=PredictionOutput)
def predict(payload: PredictionInput) -> PredictionOutput:
    modele_disponible()

    # TODO 4.2.b - Construire l'entrée du modèle, prédire, appliquer le seuil, renvoyer PredictionOutput.
    X = pd.DataFrame([payload.model_dump()])
    proba = float(model.predict_proba(X)[0, 1])
    seuil = float(meta["decision_threshold"])

    # TODO 4.2.c - Ajouter les avertissements métier (voir le document de TP).
    warnings: list[str] = []
    if payload.Month not in meta.get("months_seen_in_training", []):  # Jan et Apr
        warnings.append(
            f"Mois '{payload.Month}' absent des données d'entraînement : prédiction moins fiable."
        )

    return PredictionOutput(
        purchase_probability=round(proba, 4),
        predicted_purchase=proba >= seuil,
        decision_threshold=seuil,
        model_version=meta["model_version"],
        warnings=warnings,
    )


# Complémentaire C4.1 — fiche du modèle
