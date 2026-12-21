import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

import pandas as pd
import plotly.express as px
import streamlit as st

from culturecarbon import Activity, Levers, Project, compare, compute, load_factors
from culturecarbon.demo import demo_project

st.set_page_config(page_title="Carbone des projets culturels", layout="wide")
st.title("Empreinte carbone d'un cycle d'expositions")
st.caption("Périmètre élargi (alimentation, commuting, prestataires) et comparaison de scénarios. Prototype open source.")
st.warning("Facteurs d'émission indicatifs (ordres de grandeur) : à vérifier avant tout usage officiel. Voir data/factors.csv.")

factors = load_factors()

if "table" not in st.session_state:
    st.session_state.table = pd.DataFrame(
        [{"expo": a.expo, "key": a.key, "quantity": a.quantity, "note": a.note} for a in demo_project().activities]
    )

with st.sidebar:
    st.header("Leviers de réduction")
    sea = st.slider("Fret aérien basculé en maritime", 0, 100, 0, format="%d%%") / 100
    train = st.slider("Vols courts basculés en train", 0, 100, 0, format="%d%%") / 100
    reuse = st.slider("Scénographie réemployée (expos 2 et 3)", 0, 100, 0, format="%d%%") / 100
    veg = st.slider("Repas viande remplacés par végétarien", 0, 100, 0, format="%d%%") / 100
    transit = st.slider("Commuting voiture vers transports en commun", 0, 100, 0, format="%d%%") / 100
    inc_commute = st.checkbox("Inclure le commuting dans le total", value=True)

tab_edit, tab_res = st.tabs(["Données du projet", "Résultats"])

with tab_edit:
    st.write("Remplace les hypothèses de démo par tes données réelles (quantités par poste).")
    st.session_state.table = st.data_editor(
        st.session_state.table,
        num_rows="dynamic",
        width="stretch",
        column_config={"key": st.column_config.SelectboxColumn("key", options=list(factors.index), required=True)},
    )

table = st.session_state.table.dropna(subset=["expo", "key", "quantity"])
project = Project("Projet", [Activity(r.expo, r.key, float(r.quantity), str(r.note or "")) for r in table.itertuples()])
levers = Levers(sea, train, reuse, veg, transit)

with tab_res:
    cmp = compare(project, levers, factors, inc_commute)
    total = cmp.loc["TOTAL"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Base", f"{total.base_t:,.1f} tCO2e")
    c2.metric("Scénario", f"{total.scenario_t:,.1f} tCO2e")
    pct = 0 if total.base_t == 0 else 100 * total.gain_t / total.base_t
    c3.metric("Gain", f"{total.gain_t:,.1f} tCO2e", f"-{pct:.0f}%")

    body = cmp.drop(index="TOTAL").reset_index().melt(id_vars="categorie", value_vars=["base_t", "scenario_t"], var_name="scenario", value_name="tCO2e")
    st.plotly_chart(px.bar(body, x="categorie", y="tCO2e", color="scenario", barmode="group"), width="stretch")

    detail = compute(project, factors)
    by_expo = detail.groupby(["expo", "categorie"]).kgco2e.sum().div(1000).reset_index(name="tCO2e")
    st.plotly_chart(px.bar(by_expo, x="expo", y="tCO2e", color="categorie", title="Base par exposition"), width="stretch")

    st.dataframe(cmp, width="stretch")
    st.download_button("Exporter le détail (CSV)", detail.to_csv(index=False).encode(), "detail_carbone.csv", "text/csv")
