"""Citazioni — La Costituzione nella legislazione ordinaria."""

import altair as alt
import streamlit as st
from lab_connectors.formatters import fmt_num
from sources import load_mart

st.title("📝 Citazioni Legislative")
st.markdown(
    "Ogni volta che una legge ordinaria cita un articolo della Costituzione, "
    "lo registriamo. Ecco quali articoli sono più richiamati dal legislatore."
)

# ── Dati (MART citazioni) ───────────────────────────────────────────
df_cit = load_mart("citazioni_legislative", "mart_citazioni")

# ── KPI ─────────────────────────────────────────────────────────────
n_citazioni = int(df_cit["peso"].sum())
n_articoli = int(df_cit["articolo"].nunique())
n_fonti = int(df_cit["fonte_filename"].nunique())
anno_min = int(df_cit["fonte_anno"].min())
anno_max = int(df_cit["fonte_anno"].max())

k1, k2, k3, k4 = st.columns(4)
k1.metric("📝 Citazioni totali", fmt_num(n_citazioni))
k2.metric("📜 Articoli citati", fmt_num(n_articoli))
k3.metric("📄 Fonti", fmt_num(n_fonti))
k4.metric("📅 Periodo", f"{anno_min}–{anno_max}")

st.markdown("---")

# ── Top articoli citati ─────────────────────────────────────────────
st.subheader("🏆 Articoli più citati")

df_top = (
    df_cit.groupby("articolo", as_index=False)["peso"]
    .sum()
    .rename(columns={"peso": "n_citazioni"})
    .sort_values("n_citazioni", ascending=False)
    .head(20)
)
df_top["heading"] = "Art. " + df_top["articolo"].astype(str)

chart_top = (
    alt.Chart(df_top)
    .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, color="#6366f1")
    .encode(
        y=alt.Y("heading:N", title="", sort="-x"),
        x=alt.X("n_citazioni:Q", title="N. citazioni"),
        tooltip=["heading", alt.Tooltip("n_citazioni:Q", title="Citazioni", format=",")],
    )
    .properties(height=450)
)
st.altair_chart(chart_top, width="stretch")

st.markdown("---")

# ── Trend temporale ─────────────────────────────────────────────────
st.subheader("📈 Citazioni nel tempo")

df_trend = (
    df_cit[df_cit["fonte_anno"] >= 1948]
    .groupby("fonte_anno", as_index=False)["peso"]
    .sum()
    .rename(columns={"fonte_anno": "anno", "peso": "n_citazioni"})
    .sort_values("anno")
)

chart_trend = (
    alt.Chart(df_trend)
    .mark_line(point=True, strokeWidth=2, color="#6366f1")
    .encode(
        x=alt.X("anno:O", title="Anno", axis=alt.Axis(labelAngle=-45)),
        y=alt.Y("n_citazioni:Q", title="N. citazioni"),
        tooltip=["anno", alt.Tooltip("n_citazioni:Q", title="Citazioni", format=",")],
    )
    .properties(height=280)
)
st.altair_chart(chart_trend, width="stretch")

st.markdown("---")

# ── Per tipo di fonte ───────────────────────────────────────────────
st.subheader("📂 Citazioni per tipo di fonte")

df_tipo = (
    df_cit.groupby("fonte_tipo", as_index=False, dropna=False)["peso"]
    .sum()
    .rename(columns={"peso": "n"})
    .sort_values("n", ascending=False)
)

if not df_tipo.empty:
    chart_tipo = (
        alt.Chart(df_tipo)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, color="#059669")
        .encode(
            y=alt.Y("fonte_tipo:N", title="", sort="-x"),
            x=alt.X("n:Q", title="N. citazioni"),
            tooltip=["fonte_tipo", alt.Tooltip("n:Q", title="Citazioni", format=",")],
        )
        .properties(height=200)
    )
    st.altair_chart(chart_tipo, width="stretch")

st.caption(
    "Fonte: italia-corpus · Riferimenti nella legislazione ordinaria "
    "agli articoli della Costituzione Italiana"
)
