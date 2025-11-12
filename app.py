import re
import json
import sqlite3
from datetime import datetime
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ----------------------------
# 🧭 Configuration générale
# ----------------------------
st.set_page_config(page_title="Startup Evaluation - YC Style", layout="wide")
st.title("🚀 Grille d'Évaluation Startup - Style Y Combinator")

st.markdown("""
Cette application permet d'évaluer une idée de startup selon 5 dimensions clés :
- Attractivité marché  
- Exécution  
- Business model  
- Attractivité investisseurs  
- Alignement fondateur  

Note chaque critère de **0 à 2** :
- 0 = Non / Inexistant  
- 1 = Partiellement / à valider  
- 2 = Oui clairement / preuves concrètes
""")

# ----------------------------
# 🎯 Liste des critères
# ----------------------------
criteria = [
    ("🎯 Problème clair et douloureux", "Le projet résout-il un vrai problème, fréquent et non résolu ?"),
    ("💡 Proposition de valeur unique (UVP)", "Est-elle meilleure que les alternatives actuelles ?"),
    ("🧲 Attractivité du marché", "Taille, croissance, accessibilité du marché ?"),
    ("🌍 Internationalisation possible", "Adaptable à d'autres marchés sans pivot majeur ?"),
    ("💣 Potentiel de croissance rapide", "Scalabilité forte via viralité, tech, effet réseau ?"),

    ("🏗️ Prototype faisable rapidement (MVP)", "Peut-on lancer une V1 testable en <30j ?"),
    ("🔁 Cycle d’apprentissage rapide", "Capacité à itérer rapidement (build → measure → learn) ?"),
    ("💻 Automatisation & Tech possibles", "Peut-on automatiser ou scaler sans effort linéaire ?"),
    ("🔍 Canaux d'acquisition identifiés", "Les premiers utilisateurs sont-ils atteignables ?"),
    ("🧠 Compétences internes suffisantes", "Compétences tech, produit, data, marketing dispo ?"),

    ("💸 Modèle économique clair & rentable", "Modèle viable avec bonnes marges ?"),
    ("🔁 Récurrence ou rétention possible", "Usage fréquent ou abonnements possibles ?"),
    ("📈 Effort de travail vs revenus", "Ratio effort / revenu acceptable ?"),
    ("📊 Scalabilité opérationnelle", "Croissance sans exploser les coûts ?"),

    ("💰 Attractivité investisseurs", "Intéressant pour business angels ou VCs ?"),
    ("🪙 Comparables ont levé ?", "Des projets similaires ont-ils levé ?"),
    ("✅ Premiers signaux de traction", "Users, liste d'attente, early adopters ?"),
    ("🔎 Hypothèses testables identifiées", "Hypothèses claires et tests planifiés ?"),

    ("🧬 Founder-market fit", "Forte légitimité ou connexion personnelle au problème ?"),
    ("❤️ Motivation et alignement personnel", "Volonté et énergie pour porter ce projet 3+ ans ?")
]

sections = {
    "Marché & Opportunité": criteria[0:5],
    "Exécution": criteria[5:10],
    "Business Model": criteria[10:14],
    "Investisseurs & Traction": criteria[14:18],
    "Alignement fondateur": criteria[18:20]
}

# ----------------------------
# ⚙️ Fonctions utilitaires
# ----------------------------
def _slug(text: str) -> str:
    return re.sub(r"[^0-9a-zA-Z]+", "_", text).strip("_")

name_to_key = {name: _slug(name) for name, _ in criteria}

# ----------------------------
# 💾 Session State Init
# ----------------------------
for key in name_to_key.values():
    st.session_state.setdefault(key, 1)

# ----------------------------
# 📝 Formulaire principal
# ----------------------------
# bouton rafraischissement page 
# Fonction pour réinitialiser l'évaluation
def reset_evaluation():
    for k in name_to_key.values():
        st.session_state[k] = 1
    st.experimental_rerun()

# 🔄 Bouton pour réinitialiser tous les sliders
if st.button("🔄 Nouvelle évaluation"):
    reset_evaluation()

st.subheader("📝 Évalue chaque critère ci-dessous")
cols = st.columns(2)
for i, (crit, desc) in enumerate(criteria):
    key = name_to_key[crit]
    with cols[i % 2]:
        with st.expander(f"{crit}"):
            st.markdown(f"*{desc}*")
            st.slider("Score", 0, 2, value=st.session_state.get(key, 1), key=key)

# ----------------------------
# 📊 Calculs et résultats
# ----------------------------
results = {}
total_score = 0
total_max = 0

for section, crits in sections.items():
    section_score = sum(int(st.session_state[name_to_key[c[0]]]) for c in crits)
    section_max = len(crits) * 2
    results[section] = (section_score, section_max)
    total_score += section_score
    total_max += section_max

st.subheader("📊 Résultats par section")
for section, (scored, maxed) in results.items():
    pct = scored / maxed if maxed > 0 else 0
    st.markdown(f"**{section}** : {scored} / {maxed} ({int(pct*100)}%)")
    st.progress(pct)

st.markdown(f"### 🧮 **Score total : {total_score} / {total_max} ({int((total_score/total_max)*100)}%)**")

percent = total_score / total_max if total_max > 0 else 0
if percent >= 0.8:
    st.success("💚 Excellent potentiel ! Prêt pour une levée ou un pitch accélérateur.")
elif percent >= 0.6:
    st.info("🟡 Bonne base. À consolider sur certains points avant de scaler.")
elif percent >= 0.4:
    st.warning("🟠 Trop flou ou risqué en l'état. Il faut itérer rapidement.")
else:
    st.error("🔴 Repenser le projet ou pivoter. Trop faible pour engager plus de ressources.")

# ----------------------------
# 📈 Visualisations Plotly
# ----------------------------
st.subheader("📈 Visualisations")

section_labels = list(results.keys())
section_values = [results[s][0] for s in section_labels]
section_max_values = [results[s][1] for s in section_labels]
section_percentages = [v / m if m > 0 else 0 for v, m in zip(section_values, section_max_values)]

# Bar chart
bar_fig = go.Figure()
bar_fig.add_trace(go.Bar(x=section_labels, y=section_values, name='Score', marker_color='indianred'))
bar_fig.add_trace(go.Bar(x=section_labels, y=section_max_values, name='Max', marker_color='lightgray', opacity=0.5))
bar_fig.update_layout(barmode='group', yaxis=dict(title='Points'))
st.plotly_chart(bar_fig, use_container_width=True)

# Radar chart
radar_fig = go.Figure()
radar_fig.add_trace(go.Scatterpolar(
    r=section_percentages + [section_percentages[0]],
    theta=section_labels + [section_labels[0]],
    fill='toself',
    name='Sections'
))
radar_fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])), showlegend=False)
st.plotly_chart(radar_fig, use_container_width=True)

