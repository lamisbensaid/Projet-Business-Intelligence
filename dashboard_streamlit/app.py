"""Dashboard complémentaire au rapport Power BI — projet BI ISGB."""
import pandas as pd
import plotly.express as px
import streamlit as st
from data_utils import load_data, filter_data, kpis, rates_by

st.set_page_config(page_title="Diabète | Analyse BI", page_icon="🏥", layout="wide")
TEAL = "#137E87"
ORANGE = "#DF812F"

@st.cache_data
def get_data():
    return load_data()


def fmt(value, digits=0, suffix=""):
    if value is None:
        return "—"
    return f"{value:,.{digits}f}".replace(",", " ").replace(".", ",") + suffix


def bar_rate(data, column, label, minimum, limit=None, ordered=False):
    group = rates_by(data, column)
    group = group[group["eligibles"] >= minimum]
    if limit:
        group = group.nlargest(limit, "eligibles")
    if group.empty:
        st.info("Aucun groupe ne satisfait le seuil d'effectif.")
        return
    if ordered:
        group = group.sort_values(column)
    else:
        group = group.sort_values("taux", ascending=False)
    fig = px.bar(group, x=column, y="taux", custom_data=["eligibles", "readmissions"],
                 labels={column: label, "taux": "Taux (%)"}, color_discrete_sequence=[TEAL])
    fig.update_traces(hovertemplate="%{x}<br>Taux : %{y:.2f}%<br>Éligibles : %{customdata[0]}<br>Réadmissions : %{customdata[1]}<extra></extra>")
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=15, b=10), yaxis_rangemode="tozero", xaxis_type="category")
    st.plotly_chart(fig, use_container_width=True)

try:
    data = get_data()
except (FileNotFoundError, ValueError, KeyError) as exc:
    st.error(f"Impossible de charger les données : {exc}")
    st.info("Les CSV du pipeline doivent se trouver dans dashboard/export/ à la racine du dépôt.")
    st.stop()

st.sidebar.title("Filtres d'analyse")
st.sidebar.caption("Aucune sélection = toutes les modalités")
filters = {}
for column, label in [("gender", "Sexe"), ("age_group", "Groupe d'âge"), ("diag_group", "Diagnostic"), ("admission_type", "Type d'admission"), ("insulin", "Insuline")]:
    filters[column] = st.sidebar.multiselect(label, sorted(data[column].unique().tolist()), key=column)
minimum = st.sidebar.slider("Effectif éligible minimum par groupe", 1, 500, 30, 1, help="Ce seuil s'applique uniquement aux graphiques de taux par groupe.")
subset = filter_data(data, filters)
reference = kpis(data)
current = kpis(subset)

st.title("Réadmissions hospitalières | Diabète")
st.caption("ISGB • Business Intelligence • Données UCI 1999–2008 • Marts dbt / DuckDB")
st.markdown("Analyse interactive des hospitalisations et des profils associés à la réadmission précoce.")
if subset.empty:
    st.warning("Aucune hospitalisation ne correspond aux filtres sélectionnés.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Hospitalisations", fmt(current["hospitalisations"]))
delta = None if current["taux"] is None else fmt(current["taux"] - reference["taux"], 2, " pt")
c2.metric("Réadmission à moins de 30 j", fmt(current["taux"], 2, " %"), delta=delta, delta_color="off", help="Écart en points de pourcentage par rapport à l'ensemble des données.")
c3.metric("Séjour moyen", fmt(current["duree"], 2, " j"))
c4.metric("Patients distincts", fmt(current["patients"]))
st.caption(f"Taux = {fmt(current['readmissions'])} réadmissions précoces / {fmt(current['eligibles'])} hospitalisations éligibles. Les sorties non éligibles sont exclues uniquement du calcul du taux.")
if not current["eligibles"]:
    st.warning("Aucune hospitalisation éligible : le taux de réadmission n'est pas défini.")

profiles, care, validation = st.tabs(["Profils & diagnostics", "Parcours de soins", "Validation des KPI"])
with profiles:
    a, b = st.columns(2)
    with a:
        st.subheader("Réadmission selon l'âge")
        bar_rate(subset, "age_group", "Âge", minimum, ordered=True)
    with b:
        st.subheader("Réadmission selon le diagnostic")
        bar_rate(subset, "diag_group", "Diagnostic", minimum)
    st.subheader("Spécialités médicales")
    st.caption("Les 12 spécialités ayant le plus d'hospitalisations éligibles après application du seuil.")
    bar_rate(subset, "medical_specialty", "Spécialité", minimum, limit=12)
with care:
    a, b = st.columns(2)
    with a:
        st.subheader("Hospitalisations antérieures")
        bar_rate(subset, "sejours_anterieurs", "Nombre de séjours antérieurs", minimum, ordered=True)
    with b:
        st.subheader("Réadmission selon l'insuline")
        bar_rate(subset, "insulin", "Modalité de traitement", minimum)
    st.subheader("Distribution des durées de séjour")
    freq = subset.groupby("time_in_hospital").size().reset_index(name="hospitalisations")
    fig = px.bar(freq, x="time_in_hospital", y="hospitalisations", labels={"time_in_hospital": "Durée (jours)", "hospitalisations": "Hospitalisations"}, color_discrete_sequence=[ORANGE])
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=15, b=10), xaxis=dict(dtick=1))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Les associations observées sont descriptives et ne démontrent pas une causalité.")
with validation:
    st.subheader("Comparaison avec le périmètre global")
    rows = [("Hospitalisations", "hospitalisations", 0, ""), ("Patients distincts", "patients", 0, ""), ("Hospitalisations éligibles", "eligibles", 0, ""), ("Réadmissions précoces éligibles", "readmissions", 0, ""), ("Taux de réadmission", "taux", 2, " %"), ("Durée moyenne de séjour", "duree", 2, " j")]
    table = pd.DataFrame([{"Indicateur": label, "Périmètre global": fmt(reference[key], digits, suffix), "Sélection": fmt(current[key], digits, suffix)} for label, key, digits, suffix in rows])
    st.dataframe(table, hide_index=True, use_container_width=True)
    st.subheader("Export des résultats agrégés")
    export = rates_by(subset, "age_group")
    export = export[export["eligibles"] >= minimum]
    st.download_button("Télécharger l'analyse par âge (CSV)", export.to_csv(index=False).encode("utf-8-sig"), file_name="readmissions_par_age.csv", mime="text/csv")
    st.caption("Les résultats sont calculés à partir des CSV du pipeline, et non saisis manuellement.")
st.divider()
st.caption("Projet académique • Visualisation complémentaire à Power BI • Aucune utilisation clinique individuelle.")
