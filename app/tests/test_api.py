"""
Tests automatisés de l'API — Jour 4, activité 4.5.

Lancement (depuis app/, après python train_model.py) :
    pytest -q
TestClient appelle l'API sans lancer de serveur.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app, model

client = TestClient(app)
avec_modele = pytest.mark.skipif(
    model is None, reason="modèle absent : lancez python train_model.py"
)

EXEMPLE = {
    "Administrative": 2,
    "Administrative_Duration": 45.0,
    "Informational": 0,
    "Informational_Duration": 0.0,
    "ProductRelated": 25,
    "ProductRelated_Duration": 900.0,
    "BounceRates": 0.01,
    "ExitRates": 0.03,
    "PageValues": 12.5,
    "SpecialDay": 0.0,
    "Month": "Nov",
    "OperatingSystems": 2,
    "Browser": 2,
    "Region": 1,
    "TrafficType": 2,
    "VisitorType": "Returning_Visitor",
    "Weekend": False,
}


def test_health():
    """Fourni."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# TODO 4.5.a — Test d'une prédiction valide : statut 200, format de la réponse, bornes de la valeur prédite.
@avec_modele
def test_prediction_valide():
    r = client.post("/predict", json=EXEMPLE)
    assert r.status_code == 200
    rep = r.json()
    for champ in [
        "purchase_probability",
        "predicted_purchase",
        "decision_threshold",
        "model_version",
        "warnings",
    ]:
        assert champ in rep
    assert 0 <= rep["purchase_probability"] <= 1
    assert rep["predicted_purchase"] == (
        rep["purchase_probability"] >= rep["decision_threshold"]
    )


# TODO 4.5.b — Test d'une valeur hors bornes -> 422.
@pytest.mark.parametrize(
    "champ, valeur",
    [
        ("BounceRates", 1.5),
        ("ProductRelated", -3),
        ("Month", "Janvier"),
        ("VisitorType", "VIP"),
    ],
)
def test_valeur_hors_bornes(champ, valeur):
    donnees = {**EXEMPLE, champ: valeur}
    r = client.post("/predict", json=donnees)
    assert r.status_code == 422


# TODO 4.5.c — Test d'un champ manquant -> 422.
def test_champ_manquant():
    donnees = {k: v for k, v in EXEMPLE.items() if k != "PageValues"}
    r = client.post("/predict", json=donnees)
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "missing"


# TODO 4.5.d — Test d'un champ en trop -> 422.
def test_champ_en_trop():
    donnees = {**EXEMPLE, "Revenue": True}
    r = client.post("/predict", json=donnees)
    assert r.status_code == 422
    assert r.json()["detail"][0]["type"] == "extra_forbidden"


# TODO 4.5.e — Test de cohérence métier (voir le document de TP).
@avec_modele
def test_coherence_metier():
    engagee = {**EXEMPLE, "PageValues": 80.0}
    rebond = {
        **EXEMPLE,
        "Administrative": 0,
        "Administrative_Duration": 0.0,
        "ProductRelated": 1,
        "ProductRelated_Duration": 0.0,
        "BounceRates": 0.2,
        "ExitRates": 0.2,
        "PageValues": 0.0,
    }
    p_engagee = client.post("/predict", json=engagee).json()["purchase_probability"]
    p_rebond = client.post("/predict", json=rebond).json()["purchase_probability"]
    assert p_engagee > p_rebond


@avec_modele
def test_avertissement_mois_inconnu():
    r = client.post("/predict", json={**EXEMPLE, "Month": "Jan"})
    assert r.status_code == 200
    assert len(r.json()["warnings"]) > 0
