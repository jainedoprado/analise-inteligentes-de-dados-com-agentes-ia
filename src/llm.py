import json
import os

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metrics import (
    clientes_unicos,
    produtos_vendidos,
    receita_por_mes,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos,
)

load_dotenv()

MODELO_PADRAO = "openrouter/free"


def construir_contexto_dados(df: pd.DataFrame) -> dict[str, object]:
    mensal = receita_por_mes(df)
    mensal = mensal[mensal["mes"] != "NaT"]
    return {
        "receita_total": receita_total(df),
        "total_pedidos": total_pedidos(df),
        "ticket_medio": ticket_medio(df),
        "produtos_vendidos": produtos_vendidos(df),
        "clientes_unicos": clientes_unicos(df),
        "taxa_cancelamento_percentual": taxa_cancelamento(df),
        "receita_por_mes": mensal.to_dict("records"),
    }


def _padrao_json(valor: object) -> object:
    if hasattr(valor, "item"):  # tipos do numpy (int64, float64...)
        return valor.item()
    return str(valor)


def construir_prompt(pergunta: str, contexto_dados: dict[str, object]) -> str:
    dados = json.dumps(contexto_dados, ensure_ascii=False, default=_padrao_json)
    return f"""Você é um assistente de dados de vendas.
Responda em português do Brasil, de forma clara e sem inventar dados.
Use apenas os dados calculados abaixo. Se eles não forem suficientes para responder, diga que não sabe com base nos dados fornecidos.

Pergunta: {pergunta}
Dados calculados: {dados}"""


def perguntar_openrouter(pergunta: str, df: pd.DataFrame) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Defina OPENROUTER_API_KEY para conversar com os dados."

    try:
        with OpenRouter(api_key=api_key) as cliente:
            resposta = cliente.chat.send(
                model=os.getenv("OPENROUTER_MODEL", MODELO_PADRAO),
                messages=[
                    {
                        "role": "user",
                        "content": construir_prompt(
                            pergunta, construir_contexto_dados(df)
                        ),
                    }
                ],
            )
        conteudo = resposta.choices[0].message.content
        if isinstance(conteudo, str):
            return conteudo
        return "O modelo não retornou uma resposta válida. Tente novamente."
    except Exception as exc:
        print(exc)
        return "Não foi possível conectar ao OpenRouter. Tente novamente."