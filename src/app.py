import pandas as pd
import plotly.express as px
import streamlit as st
from src.llm import perguntar_openrouter

from src.metrics import (
    ticket_medio,
    receita_por_mes,
    total_pedidos,
    receita_total,
)


@st.cache_data
def carregar_dados():  # original: load_data
    return pd.read_csv("data_processed/sales_clean.csv", sep=";", decimal=",")
def chat_dados():
    st.title(":material/forum: :violet[Converse com os dados]", anchor=False)
    st.caption("Pergunte sobre os indicadores calculados no painel.")

    mensagens = st.session_state.setdefault("mensagens_chat_dados", [])
    for mensagem in mensagens:
        with st.chat_message(mensagem["role"], avatar=mensagem.get("avatar")):
            st.write(mensagem["content"])

    if pergunta := st.chat_input("Faça uma pergunta sobre os dados"):
        mensagens.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.write(pergunta)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando os dados..."):
                resposta = perguntar_openrouter(pergunta, carregar_dados())
            st.write(resposta)
        mensagens.append(
            {
                "role": "assistant",
                "content": resposta,
                "avatar": ":material/robot_2:",
            }
        )

def main():
    st.set_page_config(
        page_title="DataPilot",
        page_icon=":material/analytics:",
        layout="wide",
    )

    df = carregar_dados()  # original: load_data()

    with st.sidebar:
        st.subheader(":material/tune: Controlo")
        st.caption("Filtre a visualização")
        categorias = st.pills(
            "Categorias",
            sorted(df["categoria"].unique()),
            selection_mode="multi",
            width="stretch",
            key="categories",
        )

    df_filtrado = (
        df[df["categoria"].isin(categorias)] if categorias else df
    )

    dados = receita_por_mes(df_filtrado)
    dados = dados[dados["mes"] != "NaT"]  # ignora pedidos com data inválida

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        with st.container(gap="xxsmall"):
            st.title(":material/space_dashboard: :violet[DataPilot]", anchor=False)
            st.caption("Visão consolidada das vendas por categoria e período.")
            st.badge(
                "Painel de vendas",
                icon=":material/space_dashboard:",
                color="violet",
            )

    st.space("small")

 
    painel_receita, painel_secundario = st.columns([1.65, 1])
    painel_receita.metric(
        ":violet-badge[:material/paid: Receita total]",
        f"R$ {receita_total(df_filtrado):.2f}",
        border=True,
        height=280,
        chart_data=dados["receita"], 
        chart_type="area",
        delta_color="violet",
    )

    with painel_secundario:
        st.metric(
            ":blue-badge[:material/receipt_long: Pedidos]",
            total_pedidos(df_filtrado),  
            border=True,
            height=132,
        )
        st.metric(
            ":green-badge[:material/analytics: Ticket médio]",
            f"R$ {ticket_medio(df_filtrado):.2f}",
            border=True,
            height=132,
        )

    st.space("small")

    fig = px.line(dados, x="mes", y="receita", markers=True)
    fig.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b4befe", "size": 7},
        fill="tozeroy",
        fillcolor="rgba(203, 166, 247, 0.08)",
    )
    fig.update_yaxes(tickprefix="R$ ", tickformat="-s")

    with st.container(border=True):
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.subheader(":material/show_chart: Receita por mês")
            st.badge("Mensal", color="blue")
            st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": False},
        )

    st.divider()
    chat_dados()


if __name__ == "__main__":
    main()