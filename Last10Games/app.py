import streamlit as st
import time
from collections import Counter
from mwrogue.esports_client import EsportsClient

site = EsportsClient("lol")

def safe_query(**kwargs):
    while True:
        try:
            return site.cargo_client.query(**kwargs)
        except Exception:
            time.sleep(10)

st.title("📊 Confrontos CBLOL")

times_cblol = [
    "Fluxo W7M",
    "FURIA",
    "Leviatan",
    "LOUD",
    "paiN Gaming",
    "RED Canids",
    "Vivo Keyd Stars",
    "LØS"
]

time1 = st.selectbox("Escolha o Time 1", times_cblol)

times_disponiveis = [t for t in times_cblol if t != time1]

time2 = st.selectbox("Escolha o Time 2", times_disponiveis)

if st.button("Buscar confrontos"):
    
    query = f"""
    (
        Tournament LIKE '%CBLOL%' OR
        Tournament LIKE '%LTA%'
    )
    AND
    (
        (Team1='{time1}' AND Team2='{time2}') OR
        (Team1='{time2}' AND Team2='{time1}')
    )
    """
    with st.spinner("Buscando dados..."):
        response = safe_query(
            tables="ScoreboardGames",
            fields="DateTime_UTC, Team1, Team2, Winner",
            where=query,
            order_by="DateTime_UTC DESC",
            limit=10
        )
    if not response:
        st.error("Nenhum confronto encontrado.")
    else:
        resultados = []
        vencedores = []
        for game in response:
            vencedor_real = (
                game["Team1"] if game["Winner"] == "1"
                else game["Team2"]
            )
            vencedores.append(vencedor_real)
            resultados.append({
                "Data": game["DateTime UTC"],
                "Time 1": game["Team1"],
                "Time 2": game["Team2"],
                "Vencedor": vencedor_real
            })
        st.subheader("Últimos 10 confrontos")
        st.table(resultados)
        counter = Counter(vencedores)
        st.subheader("Retrospecto")
        for team, wins in counter.items():
            st.write(f"**{team}**: {wins} vitórias")