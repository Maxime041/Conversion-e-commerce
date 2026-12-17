"""
Contrat d'entrée / sortie de l'API (Pydantic) — Jour 4, activité 4.2.

La validation est faite ICI, avant toute prédiction : types, bornes, valeurs autorisées.
Une requête invalide reçoit une réponse 422 détaillée au lieu d'une prédiction absurde.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# TODO 4.2.a — Déclarer le contrat d'entrée : types, bornes (Field(ge=..., le=...)), valeurs autorisées (Literal),
#              extra="forbid" (champ inconnu refusé) et un exemple (json_schema_extra).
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


class PredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": EXEMPLE})
    Administrative: int = Field(ge=0, description="Pages administratives vues")
    Informational: int = Field(ge=0, description="Pages d'information vues")
    ProductRelated: int = Field(ge=0, description="Pages produits vues")
    Administrative_Duration: float = Field(
        ge=0, description="Temps sur les pages administratives (s)"
    )
    Informational_Duration: float = Field(
        ge=0, description="Temps sur les pages d'information (s)"
    )
    ProductRelated_Duration: float = Field(
        ge=0, description="Temps sur les pages produits (s)"
    )
    PageValues: float = Field(
        ge=0, description="Valeur moyenne des pages vues avant un achat"
    )
    BounceRates: float = Field(ge=0, le=1, description="Taux de rebond moyen")
    ExitRates: float = Field(ge=0, le=1, description="Taux de sortie moyen")
    SpecialDay: float = Field(ge=0, le=1, description="Proximité d'un jour spécial")
    OperatingSystems: int = Field(ge=1)
    Browser: int = Field(ge=1)
    Region: int = Field(ge=1)
    TrafficType: int = Field(ge=1)
    Month: Literal[
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "June",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    VisitorType: Literal["Returning_Visitor", "New_Visitor", "Other"]
    Weekend: bool


class PredictionOutput(BaseModel):
    """Réponse de POST /predict (fournie)."""

    purchase_probability: float
    predicted_purchase: bool
    decision_threshold: float
    model_version: str
    warnings: list[str] = []
