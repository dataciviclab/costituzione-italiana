"""Panoramica — La Costituzione italiana in numeri."""

import altair as alt
import pandas as pd
import streamlit as st
from lab_connectors.formatters import fmt_num
from sources import load_mart

st.title("📊 La Costituzione in Numeri")

# ── KPI (solo MART) ─────────────────────────────────────────────────
df_art = load_mart("articoli", "mart_articoli")
df_rev = load_mart("revisioni", "mart_revisioni_elenco")
df_atti = load_mart("atti_promovimento", "mart_atti_promovimento")
df_cit = load_mart("citazioni_legislative", "mart_citazioni")
df_pron = load_mart("pronunce", "mart_pronunce")
df_esiti = load_mart("massime", "mart_esiti")

n_articoli = len(df_art)
n_modifiche = len(df_rev)
n_giudizi = len(df_atti)
n_citazioni = int(df_cit["peso"].sum())
n_pronunce = len(df_pron)

esiti = dict(zip(df_esiti["esito"], df_esiti["n_massime"], strict=True))
n_accolte = int(esiti.get("illegittimo", 0))
n_respinte = int(esiti.get("non_fondata", 0) + esiti.get("manifestamente_infondata", 0))
n_inammissibili = int(esiti.get("inammissibile", 0))

k1, k2, k3, k4 = st.columns(4)
k1.metric("📜 Articoli", fmt_num(n_articoli))
k2.metric("⚖️ Giudizi Corte", fmt_num(n_giudizi))
k3.metric("📝 Citazioni legislative", fmt_num(n_citazioni))
k4.metric("📋 Pronunce", fmt_num(n_pronunce))

k5, k6, k7 = st.columns(3)
k5.metric("✅ Accolti", fmt_num(n_accolte))
k6.metric("❌ Respinti", fmt_num(n_respinte))
total = n_accolte + n_respinte + n_inammissibili
k7.metric("🎯 Tasso accoglimento", f"{n_accolte / total * 100:.1f}%" if total else "—")

st.markdown("---")

# ── Heatmap per parte ───────────────────────────────────────────────
st.subheader("🗺️ Mappa della Costituzione")

parti_order = [
    "Principi fondamentali",
    "Parte prima: diritti e doveri dei cittadini",
    "Parte seconda: ordinamento della repubblica",
]

df_heat = (
    df_atti[df_atti["parametro_articolo"].notna()]
    .groupby("parametro_articolo", as_index=False)
    .size()
    .rename(columns={"size": "n_giudizi"})
)
df_heat["parametro_articolo"] = df_heat["parametro_articolo"].astype(int)
df_ref = df_art[df_art["articolo"].notna()][["articolo", "parte", "heading"]].copy()
df_ref["articolo"] = df_ref["articolo"].astype(int)
df_heat = df_heat.merge(
    df_ref, left_on="parametro_articolo", right_on="articolo", how="inner"
)
df_heat["parte_ord"] = pd.Categorical(df_heat["parte"], categories=parti_order, ordered=True)

col_left, col_right = st.columns(2)

with col_left:
    st.markdown("**Articoli per parte**")
    df_parti = (
        df_heat.groupby("parte_ord", observed=True)
        .agg(n_articoli=("articolo", "nunique"), n_giudizi=("n_giudizi", "sum"))
        .reset_index()
    )
    chart_parti = (
        alt.Chart(df_parti)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("n_articoli:Q", title="N. articoli"),
            y=alt.Y("parte_ord:N", title="", sort=parti_order),
            color=alt.Color(
                "parte_ord:N",
                legend=None,
                scale=alt.Scale(
                    domain=parti_order,
                    range=["#2563eb", "#059669", "#d97706"],
                ),
            ),
        )
        .properties(height=180)
    )
    st.altair_chart(chart_parti, width="stretch")

with col_right:
    st.markdown("**Giudizi per parte**")
    chart_giudizi = (
        alt.Chart(df_parti)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("n_giudizi:Q", title="N. giudizi"),
            y=alt.Y("parte_ord:N", title="", sort=parti_order),
            color=alt.Color(
                "parte_ord:N",
                legend=None,
                scale=alt.Scale(
                    domain=parti_order,
                    range=["#2563eb", "#059669", "#d97706"],
                ),
            ),
        )
        .properties(height=180)
    )
    st.altair_chart(chart_giudizi, width="stretch")

st.markdown("---")

# ── Articoli più contestati ─────────────────────────────────────────
st.subheader("🔥 Articoli più contestati")

df_top = (
    df_heat.nlargest(10, "n_giudizi")[["heading", "parte", "n_giudizi"]]
    .reset_index(drop=True)
)

chart_top = (
    alt.Chart(df_top)
    .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, color="#dc2626")
    .encode(
        y=alt.Y("heading:N", title="", sort="-x"),
        x=alt.X("n_giudizi:Q", title="N. giudizi"),
        tooltip=["heading", alt.Tooltip("n_giudizi:Q", title="Giudizi", format=",")],
    )
    .properties(height=300)
)
st.altair_chart(chart_top, width="stretch")

st.markdown("---")

# ── Top citazioni ───────────────────────────────────────────────────
st.subheader("📝 Articoli più citati nella legislazione")

df_cit_top = load_mart("citazioni_legislative", "mart_citazioni_per_articolo")[
    ["articolo", "n_citazioni"]
]
df_cit_top = df_cit_top.merge(df_ref[["articolo", "heading"]], on="articolo", how="left")
df_cit_top = df_cit_top.nlargest(10, "n_citazioni")[["heading", "n_citazioni"]]

chart_cit = (
    alt.Chart(df_cit_top)
    .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, color="#6366f1")
    .encode(
        y=alt.Y("heading:N", title="", sort="-x"),
        x=alt.X("n_citazioni:Q", title="N. citazioni"),
        tooltip=["heading", alt.Tooltip("n_citazioni:Q", title="Citazioni", format=",")],
    )
    .properties(height=300)
)
st.altair_chart(chart_cit, width="stretch")

st.caption(
    "Fonte: costituzione-italiana · DataCivicLab · "
    "Testo: Wikisource CC BY-SA 3.0 · Giurisprudenza: Corte Costituzionale CC BY-SA 3.0"
)
