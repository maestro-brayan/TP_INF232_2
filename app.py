import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
import os

# ─────────────────────────────────────────────
# CONFIG GÉNÉRALE
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="EpiduralCam",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CSS PERSONNALISÉ
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Fond général */
    .stApp { background-color: #f0f4f8; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a5276 0%, #2e86c1 100%);
    }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] .stRadio label { color: white !important; }

    /* Titres */
    h1 { color: #1a5276; font-weight: 800; }
    h2 { color: #2e86c1; }
    h3 { color: #1a5276; }

    /* Cards métriques */
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        border-left: 5px solid #2e86c1;
        margin-bottom: 16px;
    }
    .metric-value { font-size: 2.2rem; font-weight: 800; color: #1a5276; }
    .metric-label { font-size: 0.9rem; color: #666; margin-top: 4px; }

    /* Bannière hero */
    .hero-banner {
        background: linear-gradient(135deg, #1a5276, #2e86c1, #85c1e9);
        border-radius: 16px;
        padding: 36px 40px;
        color: white;
        margin-bottom: 28px;
    }
    .hero-banner h1 { color: white !important; font-size: 2rem; margin: 0; }
    .hero-banner p { font-size: 1.05rem; opacity: 0.9; margin-top: 10px; }

    /* Alertes succès */
    .success-box {
        background: #eafaf1;
        border-left: 5px solid #27ae60;
        border-radius: 8px;
        padding: 16px 20px;
        margin: 12px 0;
    }

    /* Section card */
    .section-card {
        background: white;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        margin-bottom: 20px;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #888;
        font-size: 0.82rem;
        padding: 20px;
        margin-top: 40px;
        border-top: 1px solid #ddd;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 24px;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# GESTION DES DONNÉES EN SESSION
# ─────────────────────────────────────────────
COLONNES = [
    "ID", "Date", "Age", "Ville", "Niveau_etude", "Situation_matrimoniale",
    "Parite", "Semaine_amenorrhee", "Type_accouchement",
    "Douleur_avant_EVA", "Douleur_apres_EVA",
    "Delai_action_min", "Duree_analgesie_h",
    "Effets_secondaires", "Satisfaction", "Recommanderait"
]

if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=COLONNES)

def ajouter_entree(row: dict):
    row["ID"] = len(st.session_state.data) + 1
    row["Date"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    new_df = pd.DataFrame([row])
    st.session_state.data = pd.concat(
        [st.session_state.data, new_df], ignore_index=True
    )

# ─────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏥 EpiduralCam")
    st.markdown("---")
    page = st.radio(
        "Navigation",
        ["🏠 Accueil", "📝 Formulaire", "📂 Import CSV/Excel",
         "📊 Analyse descriptive", "📋 Données & Export"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    nb = len(st.session_state.data)
    st.markdown(f"**{nb}** fiche(s) collectée(s)")
    st.markdown("---")
    st.markdown("*TP INF232 — EC2*  \n*Python · Streamlit*")


# ═══════════════════════════════════════════════════════════
# PAGE 1 : ACCUEIL
# ═══════════════════════════════════════════════════════════
if page == "🏠 Accueil":
    st.markdown("""
    <div class="hero-banner">
        <h1>🏥 EpiduralCam</h1>
        <p>Plateforme de collecte & d'analyse descriptive de l'analgésie péridurale<br>
        chez la jeune femme au Cameroun</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(st.session_state.data)}</div>
            <div class="metric-label">Fiches collectées</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        if len(st.session_state.data) > 0 and "Age" in st.session_state.data.columns:
            moy = round(st.session_state.data["Age"].mean(), 1)
        else:
            moy = "—"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{moy}</div>
            <div class="metric-label">Âge moyen (ans)</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        if len(st.session_state.data) > 0 and "Satisfaction" in st.session_state.data.columns:
            sat = round(st.session_state.data["Satisfaction"].mean(), 1)
        else:
            sat = "—"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{sat}/5</div>
            <div class="metric-label">Satisfaction moyenne</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📌 Contexte & Objectifs")
    st.markdown("""
    <div class="section-card">
    <p>L'<strong>analgésie péridurale</strong> est une technique d'anesthésie loco-régionale largement
    utilisée pour soulager les douleurs de l'accouchement. Au Cameroun, son accessibilité
    et son évaluation restent peu documentées, notamment chez la jeune femme en âge de procréer.</p>

    <p>Cette application vise à :</p>
    <ul>
        <li>🔵 <strong>Collecter</strong> des données standardisées sur l'expérience des patientes</li>
        <li>🟢 <strong>Analyser</strong> l'efficacité, la tolérance et la satisfaction</li>
        <li>🟡 <strong>Produire</strong> des statistiques descriptives exploitables</li>
        <li>🔴 <strong>Contribuer</strong> à l'amélioration des pratiques obstétricales au Cameroun</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🗂️ Variables collectées")
    variables = {
        "Variable": ["Âge", "Ville", "Niveau d'étude", "Situation matrimoniale",
                     "Parité", "SA (semaines)", "Type d'accouchement",
                     "Douleur avant (EVA)", "Douleur après (EVA)",
                     "Délai d'action", "Durée analgésie", "Effets secondaires", "Satisfaction"],
        "Type": ["Quantitative", "Qualitative", "Qualitative", "Qualitative",
                 "Quantitative", "Quantitative", "Qualitative",
                 "Quantitative (0–10)", "Quantitative (0–10)",
                 "Quantitative (min)", "Quantitative (h)", "Qualitative", "Quantitative (1–5)"]
    }
    st.dataframe(pd.DataFrame(variables), use_container_width=True, hide_index=True)

    st.markdown('<div class="footer">EpiduralCam · TP INF232 EC2 · 2026</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════
# PAGE 2 : FORMULAIRE
# ═══════════════════════════════════════════════════════════
elif page == "📝 Formulaire":
    st.title("📝 Fiche de collecte")
    st.markdown("Remplissez les informations de la patiente. Tous les champs sont importants.")

    with st.form("formulaire_peridurale", clear_on_submit=True):
        st.markdown("#### 👤 Profil de la patiente")
        c1, c2 = st.columns(2)
        age = c1.number_input("Âge (ans)", min_value=15, max_value=50, value=25)
        ville = c2.selectbox("Ville / Région", [
            "Yaoundé", "Douala", "Bafoussam", "Garoua", "Maroua",
            "Bertoua", "Ebolowa", "Ngaoundéré", "Buea", "Limbe", "Autre"
        ])
        niveau = c1.selectbox("Niveau d'études", [
            "Sans instruction", "Primaire", "Secondaire", "Université", "Supérieur/Grande école"
        ])
        situation = c2.selectbox("Situation matrimoniale", [
            "Célibataire", "Mariée", "Union libre", "Divorcée", "Veuve"
        ])

        st.markdown("#### 🤰 Données obstétricales")
        c3, c4 = st.columns(2)
        parite = c3.number_input("Parité (nombre d'accouchements)", min_value=0, max_value=15, value=0)
        sa = c4.number_input("Terme (semaines d'aménorrhée)", min_value=22, max_value=43, value=39)
        type_acc = st.selectbox("Type d'accouchement prévu", [
            "Voie basse spontanée", "Voie basse instrumentale", "Césarienne programmée", "Césarienne en urgence"
        ])

        st.markdown("#### 💉 Évaluation de la péridurale")
        st.info("**EVA** = Échelle Visuelle Analogique (0 = pas de douleur, 10 = douleur maximale)")
        c5, c6 = st.columns(2)
        eva_avant = c5.slider("Douleur AVANT péridurale (EVA)", 0, 10, 7)
        eva_apres = c6.slider("Douleur APRÈS péridurale (EVA)", 0, 10, 2)
        c7, c8 = st.columns(2)
        delai = c7.number_input("Délai d'action (minutes)", min_value=1, max_value=60, value=15)
        duree = c8.number_input("Durée de l'analgésie (heures)", min_value=0.5, max_value=24.0, value=4.0, step=0.5)

        st.markdown("#### ⚠️ Effets secondaires")
        effets = st.multiselect("Effets secondaires observés (plusieurs choix possibles)", [
            "Aucun", "Hypotension", "Céphalées", "Nausées/vomissements",
            "Rétention urinaire", "Prurit", "Bloc moteur", "Frissons", "Autre"
        ], default=["Aucun"])

        st.markdown("#### ⭐ Satisfaction & recommandation")
        c9, c10 = st.columns(2)
        satisfaction = c9.select_slider(
            "Niveau de satisfaction globale",
            options=[1, 2, 3, 4, 5],
            value=4,
            format_func=lambda x: ["😞 Très insatisfaite", "😕 Insatisfaite",
                                    "😐 Neutre", "😊 Satisfaite", "😍 Très satisfaite"][x-1]
        )
        recommande = c10.radio("Recommanderait la péridurale ?", ["Oui", "Non", "Peut-être"])

        submitted = st.form_submit_button("✅ Enregistrer la fiche", use_container_width=True)

    if submitted:
        row = {
            "Age": age, "Ville": ville, "Niveau_etude": niveau,
            "Situation_matrimoniale": situation, "Parite": parite,
            "Semaine_amenorrhee": sa, "Type_accouchement": type_acc,
            "Douleur_avant_EVA": eva_avant, "Douleur_apres_EVA": eva_apres,
            "Delai_action_min": delai, "Duree_analgesie_h": duree,
            "Effets_secondaires": ", ".join(effets),
            "Satisfaction": satisfaction, "Recommanderait": recommande
        }
        ajouter_entree(row)
        st.markdown(f"""
        <div class="success-box">
            ✅ <strong>Fiche enregistrée avec succès !</strong><br>
            Total collecté : <strong>{len(st.session_state.data)} fiche(s)</strong>
        </div>""", unsafe_allow_html=True)
        reduction = eva_avant - eva_apres
        st.metric("Réduction de la douleur", f"{reduction}/10 points EVA",
                  delta=f"-{reduction} (amélioration)" if reduction > 0 else "0")


# ═══════════════════════════════════════════════════════════
# PAGE 3 : IMPORT CSV/EXCEL
# ═══════════════════════════════════════════════════════════
elif page == "📂 Import CSV/Excel":
    st.title("📂 Import de données")
    st.markdown("Importez un fichier CSV ou Excel contenant des données déjà collectées.")

    # Téléchargement template
    template_df = pd.DataFrame(columns=[c for c in COLONNES if c not in ["ID", "Date"]])
    buffer = io.BytesIO()
    template_df.to_excel(buffer, index=False)
    st.download_button(
        "⬇️ Télécharger le modèle Excel vide",
        data=buffer.getvalue(),
        file_name="template_epiduralcam.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.markdown("---")
    fichier = st.file_uploader(
        "📁 Déposez votre fichier ici",
        type=["csv", "xlsx", "xls"],
        help="Formats acceptés : CSV (séparateur ; ou ,) et Excel (.xlsx, .xls)"
    )

    if fichier:
        try:
            if fichier.name.endswith(".csv"):
                try:
                    df_import = pd.read_csv(fichier, sep=";")
                except Exception:
                    df_import = pd.read_csv(fichier, sep=",")
            else:
                df_import = pd.read_excel(fichier)

            st.success(f"✅ Fichier lu : **{len(df_import)} ligne(s)** · **{len(df_import.columns)} colonne(s)**")
            st.dataframe(df_import.head(10), use_container_width=True)

            if st.button("➕ Ajouter ces données à la session", use_container_width=True):
                for col in ["ID", "Date"]:
                    if col not in df_import.columns:
                        df_import[col] = ""
                for _, row in df_import.iterrows():
                    ajouter_entree(row.to_dict())
                st.success(f"✅ {len(df_import)} fiche(s) importée(s). Total : {len(st.session_state.data)}")
        except Exception as e:
            st.error(f"❌ Erreur de lecture : {e}")


# ═══════════════════════════════════════════════════════════
# PAGE 4 : ANALYSE DESCRIPTIVE
# ═══════════════════════════════════════════════════════════
elif page == "📊 Analyse descriptive":
    st.title("📊 Analyse descriptive")

    df = st.session_state.data.copy()

    if len(df) == 0:
        st.warning("⚠️ Aucune donnée disponible. Saisissez des fiches ou importez un fichier.")
        st.stop()

    # ── KPIs ──
    st.markdown("### 📌 Indicateurs clés")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Nombre de patientes", len(df))
    k2.metric("Âge moyen", f"{df['Age'].mean():.1f} ans")
    reduction_moy = (df["Douleur_avant_EVA"] - df["Douleur_apres_EVA"]).mean()
    k3.metric("Réduction douleur moy.", f"{reduction_moy:.1f} pts EVA")
    k4.metric("Satisfaction moy.", f"{df['Satisfaction'].mean():.1f} / 5")

    st.markdown("---")

    # ── TABS ──
    tab1, tab2, tab3 = st.tabs(["📈 Distributions", "🔢 Statistiques", "🔀 Tableaux croisés"])

    with tab1:
        c1, c2 = st.columns(2)

        # Distribution âge
        fig_age = px.histogram(df, x="Age", nbins=10, color_discrete_sequence=["#2e86c1"],
                               title="Distribution de l'âge des patientes",
                               labels={"Age": "Âge (ans)", "count": "Effectif"})
        fig_age.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        c1.plotly_chart(fig_age, use_container_width=True)

        # Douleur avant/après
        fig_eva = go.Figure()
        fig_eva.add_trace(go.Box(y=df["Douleur_avant_EVA"], name="Avant", marker_color="#e74c3c"))
        fig_eva.add_trace(go.Box(y=df["Douleur_apres_EVA"], name="Après", marker_color="#27ae60"))
        fig_eva.update_layout(title="Douleur EVA : avant vs après péridurale",
                              yaxis_title="Score EVA (0–10)",
                              plot_bgcolor="white", paper_bgcolor="white")
        c2.plotly_chart(fig_eva, use_container_width=True)

        c3, c4 = st.columns(2)

        # Satisfaction
        sat_counts = df["Satisfaction"].value_counts().sort_index()
        labels_sat = {1: "Très insatisfaite", 2: "Insatisfaite",
                      3: "Neutre", 4: "Satisfaite", 5: "Très satisfaite"}
        fig_sat = px.bar(x=[labels_sat.get(i, str(i)) for i in sat_counts.index],
                         y=sat_counts.values,
                         color_discrete_sequence=["#2e86c1"],
                         title="Niveau de satisfaction",
                         labels={"x": "Satisfaction", "y": "Nombre de patientes"})
        fig_sat.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        c3.plotly_chart(fig_sat, use_container_width=True)

        # Ville
        ville_counts = df["Ville"].value_counts()
        fig_ville = px.pie(values=ville_counts.values, names=ville_counts.index,
                           title="Répartition par ville",
                           color_discrete_sequence=px.colors.sequential.Blues_r)
        c4.plotly_chart(fig_ville, use_container_width=True)

        # Délai d'action
        fig_delai = px.histogram(df, x="Delai_action_min", nbins=10,
                                 color_discrete_sequence=["#8e44ad"],
                                 title="Délai d'action de la péridurale (min)",
                                 labels={"Delai_action_min": "Délai (min)", "count": "Effectif"})
        fig_delai.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig_delai, use_container_width=True)

    with tab2:
        st.markdown("#### Statistiques des variables quantitatives")
        vars_quant = ["Age", "Semaine_amenorrhee", "Parite",
                      "Douleur_avant_EVA", "Douleur_apres_EVA",
                      "Delai_action_min", "Duree_analgesie_h", "Satisfaction"]
        vars_dispo = [v for v in vars_quant if v in df.columns]
        stats = df[vars_dispo].describe().T.round(2)
        stats.columns = ["N", "Moyenne", "Écart-type", "Min", "Q1", "Médiane", "Q3", "Max"]
        st.dataframe(stats, use_container_width=True)

        st.markdown("#### Statistiques des variables qualitatives")
        vars_qual = ["Ville", "Niveau_etude", "Situation_matrimoniale",
                     "Type_accouchement", "Recommanderait"]
        for v in vars_qual:
            if v in df.columns:
                with st.expander(f"📌 {v.replace('_', ' ')}"):
                    freq = df[v].value_counts().reset_index()
                    freq.columns = ["Modalité", "Effectif"]
                    freq["Fréquence (%)"] = (freq["Effectif"] / len(df) * 100).round(1)
                    st.dataframe(freq, use_container_width=True, hide_index=True)

    with tab3:
        st.markdown("#### Tableau croisé")
        vars_quali_all = [v for v in ["Ville", "Niveau_etude", "Situation_matrimoniale",
                                       "Type_accouchement", "Recommanderait",
                                       "Effets_secondaires"] if v in df.columns]
        c_row = st.selectbox("Variable en ligne (rows)", vars_quali_all, index=0)
        c_col = st.selectbox("Variable en colonne (columns)", vars_quali_all,
                             index=min(1, len(vars_quali_all)-1))
        if c_row != c_col:
            crosstab = pd.crosstab(df[c_row], df[c_col], margins=True, margins_name="Total")
            st.dataframe(crosstab, use_container_width=True)

            fig_heat = px.imshow(
                pd.crosstab(df[c_row], df[c_col]),
                color_continuous_scale="Blues",
                title=f"Heatmap : {c_row} × {c_col}",
                text_auto=True
            )
            st.plotly_chart(fig_heat, use_container_width=True)
        else:
            st.warning("Choisissez deux variables différentes.")


# ═══════════════════════════════════════════════════════════
# PAGE 5 : DONNÉES & EXPORT
# ═══════════════════════════════════════════════════════════
elif page == "📋 Données & Export":
    st.title("📋 Données collectées & Export")

    df = st.session_state.data.copy()

    if len(df) == 0:
        st.warning("Aucune donnée pour le moment.")
        st.stop()

    # Filtres
    st.markdown("#### 🔍 Filtres")
    c1, c2 = st.columns(2)
    if "Ville" in df.columns and df["Ville"].nunique() > 0:
        villes = ["Toutes"] + sorted(df["Ville"].dropna().unique().tolist())
        ville_f = c1.selectbox("Filtrer par ville", villes)
        if ville_f != "Toutes":
            df = df[df["Ville"] == ville_f]
    if "Age" in df.columns:
        age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
        if age_min < age_max:
            age_range = c2.slider("Filtrer par âge", age_min, age_max, (age_min, age_max))
            df = df[(df["Age"] >= age_range[0]) & (df["Age"] <= age_range[1])]

    st.markdown(f"**{len(df)} fiche(s) affichée(s)**")
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Export
    st.markdown("#### 💾 Exporter les données")
    col_csv, col_excel = st.columns(2)

    csv_data = df.to_csv(index=False, sep=";").encode("utf-8-sig")
    col_csv.download_button(
        "⬇️ Télécharger CSV",
        data=csv_data,
        file_name=f"epiduralcam_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
        use_container_width=True
    )

    excel_buffer = io.BytesIO()
    df.to_excel(excel_buffer, index=False)
    col_excel.download_button(
        "⬇️ Télécharger Excel",
        data=excel_buffer.getvalue(),
        file_name=f"epiduralcam_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

    # Supprimer
    st.markdown("---")
    if st.button("🗑️ Vider toutes les données", type="secondary"):
        st.session_state.data = pd.DataFrame(columns=COLONNES)
        st.success("Données effacées.")
        st.rerun()
