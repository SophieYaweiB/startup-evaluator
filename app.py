import re
import json
import sqlite3
from datetime import datetime
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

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

# utils
def _slug(text: str) -> str:
    return re.sub(r"[^0-9a-zA-Z]+", "_", text).strip("_")

name_to_key = {name: _slug(name) for name, _ in criteria}

# session state init
for name in name_to_key:
    key = name_to_key[name]
    if key not in st.session_state:
        st.session_state[key] = 1

st.subheader("📝 Évalue chaque critère ci-dessous")
cols = st.columns(2)
for i, (crit, desc) in enumerate(criteria):
    key = name_to_key[crit]
    with (cols[i % 2]):
        with st.expander(f"{crit}"):
            st.markdown(f"*{desc}*")
            st.slider("Score", 0, 2, value=st.session_state.get(key, 1), key=key, help="0 = Non, 1 = Partiellement, 2 = Oui")

# compute results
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

st.markdown(f"### 🧮 **Score total : {total_score} / {total_max} ({int((total_score/total_max)*100) if total_max>0 else 0}%)**")

percent = total_score / total_max if total_max > 0 else 0
if percent >= 0.8:
    st.success("💚 Excellent potentiel ! Prêt pour une levée ou un pitch accélérateur.")
elif percent >= 0.6:
    st.info("🟡 Bonne base. À consolider sur certains points avant de scaler.")
elif percent >= 0.4:
    st.warning("🟠 Trop flou ou risqué en l'état. Il faut itérer rapidement.")
else:
    st.error("🔴 Repenser le projet ou pivoter. Trop faible pour engager plus de ressources.")

# Visualization: Bar chart and Radar chart for section scores
st.subheader("📈 Visualisations")

section_labels = list(results.keys())
section_values = [results[s][0] for s in section_labels]
section_max_values = [results[s][1] for s in section_labels]
section_percentages = [v / m if m > 0 else 0 for v, m in zip(section_values, section_max_values)]

# Bar chart (plotly)
bar_fig = go.Figure()
bar_fig.add_trace(go.Bar(
    x=section_labels,
    y=section_values,
    name='Score',
    marker_color='indianred'
))
bar_fig.add_trace(go.Bar(
    x=section_labels,
    y=section_max_values,
    name='Max',
    marker_color='lightgray',
    opacity=0.5
))
bar_fig.update_layout(barmode='group', yaxis=dict(title='Points'))
st.plotly_chart(bar_fig, use_container_width=True)

# Radar (polar) chart to show relative strength across sections
radar_fig = go.Figure()
radar_fig.add_trace(go.Scatterpolar(
    r=section_percentages + [section_percentages[0]] if section_percentages else [],
    theta=section_labels + [section_labels[0]] if section_labels else [],
    fill='toself',
    name='Sections'
))
radar_fig.update_layout(polar=dict(
    radialaxis=dict(visible=True, range=[0, 1])
), showlegend=False)
st.plotly_chart(radar_fig, use_container_width=True)

# Persistence: SQLite and optional Google Sheets
st.subheader("💾 Enregistrer l'évaluation")

DB_PATH = "evaluations.db"

def init_db(path=DB_PATH):
    conn = sqlite3.connect(path, check_same_thread=False)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        total_score INTEGER,
        total_max INTEGER,
        section_scores_json TEXT,
        criteria_scores_json TEXT
    )
    """)
    conn.commit()
    return conn

conn = init_db()
cur = conn.cursor()

def save_evaluation():
    created_at = datetime.utcnow().isoformat() + "Z"
    section_scores = {s: results[s][0] for s in results}
    criteria_scores = {name: int(st.session_state[name_to_key[name]]) for name, _ in criteria}
    cur.execute(
        "INSERT INTO evaluations (created_at, total_score, total_max, section_scores_json, criteria_scores_json) VALUES (?, ?, ?, ?, ?)",
        (created_at, total_score, total_max, json.dumps(section_scores, ensure_ascii=False), json.dumps(criteria_scores, ensure_ascii=False))
    )
    conn.commit()
    return cur.lastrowid

col1, col2 = st.columns([1, 2])
with col1:
    if st.button("Enregistrer cette évaluation (SQLite)"):
        row_id = save_evaluation()
        st.success(f"Évaluation enregistrée (id={row_id}).")
with col2:
    st.info("Option: Vous pouvez connecter Google Sheets via st.secrets (voir doc en bas).")

# Optional Google Sheets sync (if user configured credentials in Streamlit secrets)
gsave = st.checkbox("Enregistrer aussi sur Google Sheets (requires st.secrets.google_service_account)", value=False)
if gsave:
    try:
        import gspread
        from google.oauth2.service_account import Credentials
        sa_info = st.secrets.get("google_service_account", None)
        sheet_name = st.secrets.get("google_sheet_name", None) or st.text_input("Nom de la feuille Google Sheets", value="Startup Evaluations")
        if sa_info is None:
            st.error("Aucune clé 'google_service_account' trouvée dans st.secrets. Ajoutez le JSON du service account dans st.secrets.google_service_account.")
        else:
            creds = Credentials.from_service_account_info(sa_info, scopes=["https://www.googleapis.com/auth/spreadsheets"])
            gc = gspread.authorize(creds)
            # create or open sheet
            sh = None
            try:
                sh = gc.open(sheet_name)
            except gspread.SpreadsheetNotFound:
                sh = gc.create(sheet_name)
                st.info(f"Feuille créée: {sheet_name}. Assurez-vous que le compte de service a accès à votre Drive/Sheets.")
            worksheet = sh.sheet1
            # prepare row
            created_at = datetime.utcnow().isoformat() + "Z"
            row = {
                "created_at": created_at,
                "total_score": total_score,
                "total_max": total_max,
                **{f"section_{k}": v for k, v in ( (s, results[s][0]) for s in section_labels )},
            }
            # flatten row ordering
            header = list(row.keys())
            # ensure header exists
            existing_header = worksheet.row_values(1)
            if not existing_header:
                worksheet.append_row(header)
            values = [row.get(h, "") for h in header]
            worksheet.append_row(values)
            st.success("Sauvegarde envoyée à Google Sheets.")
    except Exception as e:
        st.exception(e)

# Show history from SQLite
st.subheader("📚 Historique des évaluations (SQLite)")
hist_df = pd.read_sql_query("SELECT id, created_at, total_score, total_max FROM evaluations ORDER BY id DESC", conn)
if hist_df.empty:
    st.info("Aucune évaluation sauvegardée.")
else:
    st.dataframe(hist_df, use_container_width=True)
    sel = st.number_input("Charger une évaluation par id (pour voir détails)", min_value=1, value=0, step=1)
    if sel > 0:
        cur.execute("SELECT * FROM evaluations WHERE id = ?", (int(sel),))
        row = cur.fetchone()
        if row:
            _, created_at, tscore, tmax, section_json, criteria_json = row
            st.markdown(f"**Évaluation #{sel} — {created_at}**")
            st.markdown(f"- Score total: {tscore} / {tmax} ({int((tscore/tmax)*100) if tmax>0 else 0}%)")
            st.markdown("**Section scores**")
            st.json(json.loads(section_json))
            st.markdown("**Critères (raw)**")
            st.json(json.loads(criteria_json))
        else:
            st.warning("ID introuvable.")

# Export history as CSV
export_df = pd.read_sql_query("SELECT * FROM evaluations ORDER BY id DESC", conn)
if not export_df.empty:
    csv = export_df.to_csv(index=False).encode("utf-8")
    st.download_button("Exporter l'historique (CSV)", csv, file_name="evaluations_history.csv", mime="text/csv")

st.markdown("---")
st.markdown("""
Notes & configuration:
- Dépendances utiles: plotly, gspread, google-auth. Installez via pip si nécessaire:
    pip install plotly gspread google-auth
- Google Sheets: ajoutez votre JSON de service account dans Streamlit secrets sous la clé `google_service_account` (le JSON complet comme dict), et `google_sheet_name` si vous voulez fixer le nom de la feuille.
- La sauvegarde locale utilise SQLite (fichier evaluations.db) et fonctionne sans configuration.
- Si vous souhaitez que j'engage ces changements directement dans le dépôt, dites-moi sur quelle branche je dois pousser et je peux préparer le commit.
""")
