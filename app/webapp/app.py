"""
Interface Streamlit — Jour 4, activité 4.4.

L'interface NE charge PAS le modèle : elle APPELLE l'API (séparation front / back).
Lancement (depuis app/, l'API étant démarrée dans un autre terminal) :
    streamlit run webapp/app.py
Variable d'environnement : API_URL (défaut http://127.0.0.1:8000)
"""

from __future__ import annotations

import os
from datetime import date, timedelta

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 10

st.set_page_config(page_title="Probabilité d'achat", page_icon="🛒")
st.title("Probabilité d'achat d'une session")


def appeler_api(methode: str, chemin: str, donnees: dict | None = None):
    """Appel HTTP avec messages d'erreur compréhensibles."""
    # TODO 4.4.c — Gérer : API injoignable (message clair, pas de plantage), 422 (champs refusés), autres codes >= 400.
    try:
        r = requests.request(
            methode, f"{API_URL}{chemin}", json=donnees, timeout=TIMEOUT
        )
    except requests.exceptions.RequestException:
        st.error(
            f"API injoignable à l'adresse {API_URL}. Lancez-la depuis app/ : "
            "uvicorn api.main:app --reload"
        )
        return None
    # 422 : champs refusés par le contrat Pydantic
    if r.status_code == 422:
        st.error("Données refusées par l'API :")
        for err in r.json().get("detail", []):
            champ = err["loc"][-1]
            st.write(f"- **{champ}** : {err['msg']}")
        return None
    # Autres erreurs
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", r.text)
        except ValueError:
            detail = r.text
        st.error(f"Erreur {r.status_code} : {detail}")
        return None
    return r.json()


with st.sidebar:
    etat = appeler_api("GET", "/health")
    if etat:
        st.success(
            f"API joignable — modèle chargé : {etat['model_loaded']} (version {etat['model_version']})"
        )

# TODO 4.4.d — Afficher en permanence les limites du modèle.
st.info(
    "**Limites du modèle** : le résultat est une probabilité estimée, pas une certitude. "
    "Les mois de janvier (Jan) et avril (Apr) sont absents des données d'entraînement : "
    "les prédictions pour ces mois sont moins fiables."
)

# TODO 4.4.a — Créer les widgets de saisie adaptés aux variables attendues par l'API.
MOIS = [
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

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Navigation")
    administrative = st.number_input("Pages administratives", min_value=0, value=2)
    administrative_duration = st.number_input(
        "Durée administrative (s)", min_value=0.0, value=45.0
    )
    informational = st.number_input("Pages informatives", min_value=0, value=0)
    informational_duration = st.number_input(
        "Durée informative (s)", min_value=0.0, value=0.0
    )
    product_related = st.number_input("Pages produits", min_value=0, value=25)
    product_related_duration = st.number_input(
        "Durée produits (s)", min_value=0.0, value=900.0
    )

with col2:
    st.subheader("Comportement")
    bounce_rates = st.slider("Taux de rebond", 0.0, 1.0, 0.01, step=0.01)
    exit_rates = st.slider("Taux de sortie", 0.0, 1.0, 0.03, step=0.01)
    page_values = st.number_input(
        "Valeur des pages (PageValues)", min_value=0.0, value=12.5
    )
    special_day = st.slider("Proximité jour spécial", 0.0, 1.0, 0.0, step=0.2)

with col3:
    st.subheader("Contexte")
    month = st.selectbox("Mois", MOIS, index=MOIS.index("Nov"))
    visitor_type = st.selectbox(
        "Type de visiteur", ["Returning_Visitor", "New_Visitor", "Other"]
    )
    weekend = st.checkbox("Week-end", value=False)
    operating_systems = st.number_input(
        "Système d'exploitation (code)", min_value=1, value=2
    )
    browser = st.number_input("Navigateur (code)", min_value=1, value=2)
    region = st.number_input("Région (code)", min_value=1, value=1)
    traffic_type = st.number_input("Type de trafic (code)", min_value=1, value=2)

# Dictionnaire envoyé à l'API : mêmes noms et types que PredictionInput
donnees = {
    "Administrative": int(administrative),
    "Administrative_Duration": float(administrative_duration),
    "Informational": int(informational),
    "Informational_Duration": float(informational_duration),
    "ProductRelated": int(product_related),
    "ProductRelated_Duration": float(product_related_duration),
    "BounceRates": float(bounce_rates),
    "ExitRates": float(exit_rates),
    "PageValues": float(page_values),
    "SpecialDay": float(special_day),
    "Month": month,
    "OperatingSystems": int(operating_systems),
    "Browser": int(browser),
    "Region": int(region),
    "TrafficType": int(traffic_type),
    "VisitorType": visitor_type,
    "Weekend": bool(weekend),
}

# TODO 4.4.b — Au clic, envoyer la requête à POST /predict et afficher le résultat de façon compréhensible (st.metric).
if st.button("Prédire", type="primary"):
    resultat = appeler_api("POST", "/predict", donnees)
    if resultat:
        proba = resultat["purchase_probability"]
        seuil = resultat["decision_threshold"]
        m1, m2 = st.columns(2)
        m1.metric("Probabilité d'achat", f"{proba:.1%}")
        m2.metric(
            "Décision",
            (
                "Achat probable"
                if resultat["predicted_purchase"]
                else "Achat peu probable"
            ),
            help=f"Achat prédit si probabilité >= seuil {seuil:.2f}",
        )
        st.caption(
            f"Seuil de décision : {seuil:.2f} | Version du modèle : {resultat['model_version']}"
        )
        for avertissement in resultat["warnings"]:
            st.warning(avertissement)
