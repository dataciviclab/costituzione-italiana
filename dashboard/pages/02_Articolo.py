"""Articolo — Drill-down su un singolo articolo della Costituzione."""

import altair as alt
import streamlit as st
from lab_connectors.formatters import fmt_num
from sources import load_mart

st.title("📜 Esplora un Articolo")

# ── Selectbox (MART articoli) ───────────────────────────────────────
df_all = load_mart("articoli", "mart_articoli")
df_all = df_all[df_all["articolo"].notna()].copy()
df_all["articolo"] = df_all["articolo"].astype(int)
df_all = df_all.sort_values("articolo")
options = {row["heading"]: int(row["articolo"]) for _, row in df_all.iterrows()}

selected = st.selectbox("Scegli un articolo", list(options.keys()))
articolo_n = options[selected]

# ── Dati articolo ───────────────────────────────────────────────────
df_art = df_all[df_all["articolo"] == articolo_n]

df_atti_all = load_mart("atti_promovimento", "mart_atti_promovimento")
df_atti = df_atti_all[df_atti_all["parametro_articolo"] == articolo_n].sort_values(
    ["anno", "numero_atto"], ascending=[False, False]
)
n_giudizi = len(df_atti)
df_atti = df_atti.head(50)

df_massime = load_mart("massime", "mart_massime_esiti_per_articolo")
df_massime = (
    df_massime[df_massime["parametro_articolo"] == articolo_n][["esito", "n_massime"]]
    .rename(columns={"n_massime": "n"})
    .sort_values("n", ascending=False)
)

df_cit_all = load_mart("citazioni_legislative", "mart_citazioni")
df_cit = (
    df_cit_all[df_cit_all["articolo"] == articolo_n]
    .sort_values("fonte_anno", ascending=False)[
        ["fonte_collezione", "fonte_anno", "fonte_tipo", "contesto"]
    ]
    .head(20)
)

df_rev = load_mart("revisioni", "mart_revisioni_elenco")
n_modifiche = 0
for _, row in df_rev[df_rev["tipo"] == "modifica_costituzione"].iterrows():
    arts = row["articoli_modificati"]
    if arts is None:
        continue
    try:
        if any(int(a) == articolo_n for a in arts):
            n_modifiche += 1
    except TypeError:
        continue

# ── Header ──────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    st.subheader(selected)
    if not df_art.empty:
        st.markdown(f"> {df_art['testo'].iloc[0]}")

with col2:
    st.metric("🔧 Revisioni", fmt_num(n_modifiche))
    st.metric("⚖️ Giudizi", fmt_num(n_giudizi))
    st.metric("📝 Citazioni", fmt_num(len(df_cit)))

st.markdown("---")

# ── Esiti Corte Costituzionale ──────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("⚖️ Esiti della Corte")
    if not df_massime.empty:
        chart = (
            alt.Chart(df_massime)
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                y=alt.Y("esito:N", title="", sort="-x"),
                x=alt.X("n:Q", title="N. massime"),
                color=alt.Color(
                    "esito:N",
                    legend=None,
                    scale=alt.Scale(
                        domain=[
                            "illegittimo",
                            "misto",
                            "inammissibile",
                            "non_fondata",
                            "manifestamente_infondata",
                            "altro",
                        ],
                        range=["#dc2626", "#f59e0b", "#9ca3af", "#16a34a", "#6b7280", "#a3a3a3"],
                    ),
                ),
                tooltip=["esito", alt.Tooltip("n:Q", title="N.", format=",")],
            )
            .properties(height=250)
        )
        st.altair_chart(chart, width="stretch")
    else:
        st.info("Nessuna massima trovata per questo articolo.")

with col_b:
    st.subheader("📋 Atti di promovimento")
    if not df_atti.empty:
        st.dataframe(
            df_atti[["anno", "numero_atto", "tipo", "parametro_comma", "n_norme"]],
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("Nessun atto di promovimento trovato.")

st.markdown("---")

# ── Citazioni legislative ───────────────────────────────────────────
st.subheader("📝 Citazioni nella legislazione")
if not df_cit.empty:
    st.dataframe(df_cit, width="stretch", hide_index=True)
else:
    st.info("Nessuna citazione trovata per questo articolo.")
