"""
Interface Streamlit — Jour 4, activité 4.4 — habillée aux couleurs de MAG Sales.

L'interface NE charge PAS le modèle : elle APPELLE l'API (séparation front / back).
Lancement (depuis app/, l'API étant démarrée dans un autre terminal) :
    streamlit run webapp/app.py
Variable d'environnement : API_URL (défaut http://127.0.0.1:8000)
Thème (couleurs, polices) : app/.streamlit/config.toml
"""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 10

ICI = Path(__file__).resolve().parent
LOGO = ICI / "assets" / "logo.png"
ICONE = ICI / "assets" / "icone.png"
# Fiche du modèle (métadonnées en JSON, pas le modèle lui-même)
FICHE_MODELE = ICI.parent / "models" / "model.json"

BLEU, ROUGE = "#0066FF", "#E60019"

# Icônes (tracés SVG simples, style « trait » comme Lucide)
ICONES = {
    "navigation": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polygon points="16.2 7.8 14.1 14.1 7.8 16.2 9.9 9.9 16.2 7.8"/></svg>',
    "comportement": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
    "contexte": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
}

# Motif de la charte (barres + flèche montante), en fond du bandeau
MOTIF = """<svg class="motif" viewBox="0 0 300 160" fill="none">
<rect x="40" y="110" width="26" height="50" rx="3" fill="#fff"/><rect x="90" y="85" width="26" height="75" rx="3" fill="#fff"/>
<rect x="140" y="60" width="26" height="100" rx="3" fill="#fff"/><rect x="190" y="35" width="26" height="125" rx="3" fill="#fff"/>
<polyline points="10 120 80 80 130 95 260 15" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<polygon points="275 5 240 10 262 32" fill="#fff"/></svg>"""


def html(contenu: str) -> None:
    """Affiche du HTML de mise en forme (sans le réindenter en bloc de code)."""
    st.markdown(contenu, unsafe_allow_html=True)


def image_base64(chemin: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(chemin.read_bytes()).decode()


def titre_carte(icone: str, nom: str, aide: str) -> None:
    html(
        f'<div class="mag-carte-titre"><div class="icone">{ICONES[icone]}</div>'
        f'<div><div class="nom">{nom}</div><div class="aide">{aide}</div></div></div>'
    )


def titre_section(texte: str) -> None:
    html(f'<div class="mag-section"><h3>{texte}</h3><div class="trait"></div></div>')


FOND = "data:image/svg+xml;base64," + base64.b64encode((ICI / "assets" / "fond.svg").read_bytes()).decode()
html("<style>" + (ICI / "style.css").read_text(encoding="utf-8").replace("__FOND__", FOND) + "</style>")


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


def lire_fiche_modele() -> dict:
    """Scores du modèle, lus dans model.json (vide si le fichier manque)."""
    try:
        return json.loads(FICHE_MODELE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


# ---------- Barre du haut : logo + état de l'API ----------
barre = st.empty()  # réservée tout en haut ; un éventuel message d'erreur s'affichera dessous
etat = appeler_api("GET", "/health")
if etat:
    pastille = f'<span class="mag-pastille"><span class="point"></span>API en ligne · modèle v{etat["model_version"]}</span>'
else:
    pastille = '<span class="mag-pastille hs"><span class="point"></span>API hors ligne</span>'
with barre:
    html(
        f'<div class="mag-nav"><div class="gauche"><img src="{image_base64(LOGO)}" alt="MAG Sales">'
        f'<div class="separateur"></div><div class="produit">Conversion e-commerce</div></div>{pastille}</div>'
    )

# ---------- Bandeau de marque + scores du modèle ----------
fiche = lire_fiche_modele()
scores = fiche.get("test_metrics", {})
TUILES = [
    ("roc_auc", "AUC", "{:.2f}", "Capacité à classer acheteurs / non-acheteurs (1 = parfait)"),
    ("f1", "F1", "{:.2f}", "Équilibre précision / rappel"),
    ("precision", "Précision", "{:.0%}", "Parmi les achats prédits, part d'achats réels"),
    ("recall", "Rappel", "{:.0%}", "Parmi les achats réels, part détectée"),
    ("accuracy", "Exactitude", "{:.0%}", "Part de sessions bien classées"),
]
tuiles = "".join(
    f'<div class="mag-score" title="{aide}"><div class="valeur">{fmt.format(scores[cle])}</div>'
    f'<div class="libelle">{nom}</div></div>'
    for cle, nom, fmt, aide in TUILES
    if cle in scores
)
html(
    f"""<div class="mag-hero">{MOTIF}
<div class="surtitre">MAG Sales · Outil d'aide à la décision</div>
<h1>Probabilité d'achat<br>d'une session</h1>
<p>Décrivez une visite sur la boutique : notre modèle estime si elle va se terminer par un achat.</p>
<div class="soulignement"></div>
<div class="mag-scores">{tuiles}</div>
<div class="note">Scores du modèle mesurés sur le jeu de test (données jamais vues à l'entraînement) — survolez un score pour son explication.</div>
</div>"""
)

# TODO 4.4.d — Afficher en permanence les limites du modèle.
html(
    f'<div class="mag-limites">{ICONES["info"]}<div><b>Limites du modèle :</b> le résultat est une probabilité estimée, '
    "pas une certitude. Les mois de janvier (Jan) et avril (Apr) sont absents des données d'entraînement : "
    "les prédictions pour ces mois sont moins fiables.</div></div>"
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

titre_section("Décrire la session")
col1, col2, col3 = st.columns(3)

with col1, st.container(border=True, key="carte_navigation"):
    titre_carte("navigation", "Navigation", "Pages vues et temps passé")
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

with col2, st.container(border=True, key="carte_comportement"):
    titre_carte("comportement", "Comportement", "Engagement sur le site")
    bounce_rates = st.slider("Taux de rebond", 0.0, 1.0, 0.01, step=0.01)
    exit_rates = st.slider("Taux de sortie", 0.0, 1.0, 0.03, step=0.01)
    page_values = st.number_input(
        "Valeur des pages (PageValues)", min_value=0.0, value=12.5
    )
    special_day = st.slider("Proximité jour spécial", 0.0, 1.0, 0.0, step=0.2)

with col3, st.container(border=True, key="carte_contexte"):
    titre_carte("contexte", "Contexte", "Quand et qui visite")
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
st.write("")
if st.button("Prédire la probabilité d'achat", type="primary", width="stretch"):
    resultat = appeler_api("POST", "/predict", donnees)
    if resultat:
        proba = resultat["purchase_probability"]
        seuil = resultat["decision_threshold"]
        achat = resultat["predicted_purchase"]
        couleur = BLEU if achat else ROUGE
        decision = "Achat probable" if achat else "Achat peu probable"
        html(
            f"""
<div class="mag-resultat" style="--mag-couleur:{couleur}">
  <div class="decision">{decision}</div>
  <div class="proba">{proba:.1%}</div>
  <div class="mag-jauge">
    <div class="rempli" style="width:{proba:.1%}"></div>
    <div class="seuil" style="left:{seuil:.1%}"></div>
  </div>
  <div class="mag-legende"><span>0 %</span><span>▲ seuil de décision : {seuil:.0%}</span><span>100 %</span></div>
</div>
"""
        )
        st.caption(
            f"Achat prédit si probabilité ≥ {seuil:.2f} | Version du modèle : {resultat['model_version']}"
        )
        for avertissement in resultat["warnings"]:
            st.warning(avertissement)

html('<div class="mag-pied">MAG Sales · Conseil e-commerce — projet Conversion e-commerce</div>')
