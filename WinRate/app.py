import streamlit as st
import time
from mwrogue.esports_client import EsportsClient

site = EsportsClient("lol")

def safe_query(**kwargs):
    while True:
        try:
            return site.cargo_client.query(**kwargs)
        except Exception:
            time.sleep(10)

@st.cache_data
def buscar_dados(jogador, campeao):
    limite = 500
    desvio = 0
    todos_jogos = []

    while True:
        response = safe_query(
            tables="ScoreboardPlayers",
            fields="Champion, PlayerWin, DateTime_UTC=Data",
            where=f"Link='{jogador}' AND Champion='{campeao}'",
            order_by="DateTime_UTC DESC",
            limit=limite,
            offset=desvio
        )

        if not response:
            break

        desvio += limite
        todos_jogos.extend(response)
        time.sleep(1)

    return todos_jogos


# 🎨 Interface Streamlit
st.title("Win Rate por Campeão")

jogador = st.text_input("Digite o nome do jogador (ex: Robo)")
campeao = st.text_input("Digite o nome do campeão (ex: Rumble)")

if st.button("Buscar"):
    if jogador and campeao:
        with st.spinner("Buscando dados..."):
            todos_jogos = buscar_dados(jogador, campeao)

        if not todos_jogos:
            st.warning("Nenhum jogo encontrado.")
        else:
            contador = 0
            jogos_2026 = 0
            jogos_2026_a = []

            for p in todos_jogos:
                if str(p['PlayerWin']).lower() == 'yes':
                    contador += 1

                if p['Data'].startswith("2026"):
                    jogos_2026 += 1
                    jogos_2026_a.append(p)

            total = len(todos_jogos)
            winrate = contador / total * 100 if total else 0

            st.success(f"Total de jogos: {total}")
            st.metric("Win Rate Geral", f"{winrate:.2f}%")
            st.info(f"Jogos em 2026: {jogos_2026}")
            st.write("Resultados jogos 2026:")
            for j in jogos_2026_a:
                resultado = "Sim" if str(j['PlayerWin']).lower() == "yes" else "Não"
                st.write(f"{j['Data']}: Ganhou: {resultado}")
    else:
        st.warning("Preencha jogador e campeão.")