"""Giudici — L'anagrafica dei giudici costituzionali e la loro provenienza."""

import altair as alt
import pandas as pd
import streamlit as st
from lab_connectors.formatters import fmt_num
from sources import load_mart

st.title("🏛️ Giudici della Corte Costituzionale")
st.markdown(
    "I giudici costituzionali sono eletti da Parlamento in seduta comune, "
    "Corte di Cassazione, Consiglio di Stato e Corte dei Conti. "
    "Ecco come si distribuiscono per origine e nel tempo."
)

# ── Dati (MART giudici) ─────────────────────────────────────────────
df_g = load_mart("giudici", "mart_giudici").copy()
df_g["data_nomina"] = pd.to_datetime(df_g["data_nomina"])
df_g["data_cessazione"] = pd.to_datetime(df_g["data_cessazione"])
origini = df_g["eletto_da"].dropna()
origini = origini[origini.str.strip() != ""]

# ── KPI ─────────────────────────────────────────────────────────────
n_giudici = len(df_g)
n_origini = int(origini.nunique())
n_cessati = int(df_g["data_cessazione"].notna().sum())
n_in_carica = int(df_g["data_cessazione"].isna().sum())

k1, k2, k3, k4 = st.columns(4)
k1.metric("👤 Giudici", fmt_num(n_giudici))
k2.metric("🏛️ Origini", fmt_num(n_origini))
k3.metric("✅ In carica", fmt_num(n_in_carica))
k4.metric("🔚 Cessati", fmt_num(n_cessati))

st.markdown("---")

# ── Distribuzione per origine ───────────────────────────────────────
st.subheader("🗳️ Giudici per ente elettore")

df_orig = (
    df_g[df_g["eletto_da"].notna() & (df_g["eletto_da"].str.strip() != "")]
    .groupby("eletto_da", as_index=False)
    .agg(
        n_giudici=("nome_cognome", "count"),
        prima_nomina=("data_nomina", "min"),
        ultima_nomina=("data_nomina", "max"),
    )
    .sort_values("n_giudici", ascending=False)
)

col1, col2 = st.columns(2)
with col1:
    chart_orig = (
        alt.Chart(df_orig)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            y=alt.Y("eletto_da:N", title="", sort="-x"),
            x=alt.X("n_giudici:Q", title="N. giudici"),
            color=alt.Color(
                "eletto_da:N",
                legend=None,
                scale=alt.Scale(
                    domain=df_orig["eletto_da"].tolist(),
                    range=["#2563eb", "#059669", "#d97706", "#dc2626", "#8b5cf6"],
                ),
            ),
            tooltip=[
                "eletto_da",
                alt.Tooltip("n_giudici:Q", title="Giudici", format=","),
                "prima_nomina",
                "ultima_nomina",
            ],
        )
        .properties(height=250)
    )
    st.altair_chart(chart_orig, width="stretch")

with col2:
    for _, row in df_orig.iterrows():
        st.markdown(f"**{row['eletto_da']}** — {fmt_num(int(row['n_giudici']))} giudici")

st.markdown("---")

# ── Nomine per decennio ─────────────────────────────────────────────
st.subheader("📅 Nomine per decennio")

df_dec = df_g[df_g["data_nomina"].notna()].copy()
df_dec["decennio"] = (df_dec["data_nomina"].dt.year // 10) * 10
df_decennio = (
    df_dec.groupby(["decennio", "eletto_da"], dropna=False, as_index=False)
    .size()
    .rename(columns={"size": "n_nomine"})
    .sort_values(["decennio", "n_nomine"], ascending=[True, False])
)

if not df_decennio.empty:
    chart_dec = (
        alt.Chart(df_decennio)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("decennio:O", title="Decennio"),
            y=alt.Y("n_nomine:Q", title="N. nomine"),
            color=alt.Color("eletto_da:N", title="Eletto da"),
            tooltip=[
                "decennio",
                "eletto_da",
                alt.Tooltip("n_nomine:Q", title="Nomine", format=","),
            ],
        )
        .properties(height=300)
    )
    st.altair_chart(chart_dec, width="stretch")

st.markdown("---")

# ── Elenco completo ─────────────────────────────────────────────────
st.subheader("📋 Elenco giudici")

df_elenco = df_g[
    [
        "nome_cognome",
        "titolo",
        "eletto_da",
        "data_nomina",
        "data_giuramento",
        "data_cessazione",
    ]
].copy()
df_elenco["stato"] = df_elenco["data_cessazione"].isna().map(
    {True: "In carica", False: "Cessato"}
)
df_elenco = df_elenco.sort_values("data_nomina", ascending=False, na_position="last")

st.dataframe(df_elenco, width="stretch", hide_index=True)

st.caption(
    "Fonte: dati.cortecostituzionale.it · CC BY-SA 3.0 · "
    "Anagrafica dei giudici della Corte Costituzionale dalla sua istituzione"
)
