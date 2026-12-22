# 📊 DataPilot — Análise Inteligente de Dados com Agentes de IA

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data-150458?logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-interface-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-gr%C3%A1ficos-3F4F75?logo=plotly&logoColor=white)
![OpenRouter](https://img.shields.io/badge/OpenRouter-LLM-6467F2)

Painel de vendas com um assistente de IA que responde perguntas sobre os dados. O projeto limpa um arquivo de vendas, calcula indicadores com Python, mostra tudo em uma interface web e permite conversar com os números usando um modelo de linguagem (LLM).

> 🎓 **Projeto de conclusão do curso _Dados com Python e IA_ da [DIO](https://www.dio.me/)**, desenvolvido com as orientações do especialista **Guilherme Carvalho**.

---

## 💡 A ideia em uma frase

```text
Python calcula  →  LLM explica  →  Interface mostra
```

| Camada | Quem faz | O que faz |
|---|---|---|
| 🧮 **Calcula** | Python (pandas) | Limpa os dados e calcula todas as métricas. Os números vêm do código, não da IA. |
| 💬 **Explica** | LLM (via OpenRouter) | Recebe a pergunta e os números **já calculados** e responde em português, sem inventar dados. |
| 🖥️ **Mostra** | Streamlit + Plotly | Exibe os cards, o gráfico, o filtro por categoria e o chat. |

> ⚠️ **A memória não é persistente.** O histórico do chat fica guardado apenas na sessão do navegador (`st.session_state`). Ao recarregar a página ou fechar o app, a conversa é apagada. Nada é salvo em banco de dados ou arquivo.

### Por que separar assim?

Modelos de linguagem são bons em explicar, mas ruins em fazer contas e tendem a inventar números. Por isso, o cálculo fica com o Python, que é exato e verificável, e o LLM só recebe os resultados prontos, com a instrução de **usar apenas os dados fornecidos** e dizer que não sabe quando a informação não estiver neles.

---

## 🏗️ Arquitetura

```mermaid
flowchart LR
    A[raw/sales.csv<br/>dados brutos] --> B[etl.py<br/>limpeza]
    B --> C[data_processed/<br/>sales_clean.csv]
    C --> D[metrics.py<br/>indicadores]
    D --> E[app.py<br/>painel Streamlit]
    D --> F[llm.py<br/>monta o prompt]
    F --> G[OpenRouter<br/>modelo de IA]
    G --> E
```

---

## ✨ Funcionalidades

- **Limpeza de dados (ETL):** padroniza status, converte datas, remove duplicatas e cria a coluna de receita.
- **Indicadores de vendas:** receita total, número de pedidos, ticket médio, produtos vendidos, clientes únicos, taxa de cancelamento e receita por mês.
- **Painel interativo:** cards de métricas, gráfico de receita mensal e filtro por categoria.
- **Chat com os dados:** perguntas em linguagem natural, respondidas com base nas métricas calculadas.

---

## 🗂️ Estrutura do projeto

```text
datapilot/
├── main.py                 # ponto de entrada da aplicação
├── README.md
├── .env                    # chave da API (NÃO vai para o GitHub)
├── .gitignore
├── raw/                    # dados brutos
│   └── sales.csv
├── data_processed/         # dados limpos (gerado pelo ETL)
│   └── sales_clean.csv
└── src/
    ├── etl.py              # extração, transformação e carga
    ├── metrics.py          # funções que calculam os indicadores
    ├── llm.py              # prompt e chamada ao modelo de IA
    └── app.py              # interface Streamlit
```

---

## 🧹 Pipeline de dados (ETL)

O arquivo de vendas original tem problemas de qualidade de propósito, como status com caixas diferentes (`CONCLUIDO`, `Concluido`, ` concluido`) e datas inválidas. O `etl.py` trata isso em três etapas:

1. **Extração:** lê o CSV bruto com pandas.
2. **Transformação:**
   - `data` convertida com `pd.to_datetime(..., errors="coerce")` (datas inválidas viram vazio);
   - `mes` criado a partir da data;
   - `status` padronizado com `.str.strip().str.lower()`;
   - linhas duplicadas removidas com `drop_duplicates()`;
   - `receita = quantidade * preco_unitario`.
3. **Carga:** salva o resultado em `data_processed/sales_clean.csv` (separador `;` e decimal `,`).

---

## 📐 Métricas calculadas

Os indicadores de receita, pedidos, produtos e clientes consideram **apenas pedidos concluídos**. A taxa de cancelamento usa todos os pedidos.

| Função | Indicador |
|---|---|
| `receita_total` | Soma da receita dos pedidos concluídos |
| `total_pedidos` | Quantidade de pedidos concluídos |
| `ticket_medio` | Receita total dividida pelo número de pedidos |
| `produtos_vendidos` | Soma das quantidades vendidas |
| `clientes_unicos` | Clientes distintos com pedidos concluídos |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `receita_por_mes` | Receita agrupada por mês |

---

## 🚀 Como executar

### 1. Clonar o repositório

### 2. Criar o ambiente virtual (opcional, recomendado)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install pandas streamlit plotly python-dotenv openrouter
```

### 4. Configurar a chave da API

Crie uma conta e uma chave de API no [OpenRouter](https://openrouter.ai/). Depois, na pasta `datapilot`, crie um arquivo chamado `.env`:

```env
OPENROUTER_API_KEY=cole_sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

- Sem aspas e sem espaços ao redor do `=`.
- `openrouter/free` usa um modelo gratuito. Modelos gratuitos podem ter limites de uso e disponibilidade.
- O `.env` já está no `.gitignore`. **Nunca suba sua chave para o GitHub.**

> O painel funciona mesmo sem a chave. Sem ela, apenas o chat avisa que é preciso configurá-la.

### 5. Gerar os dados limpos

```bash
python src/etl.py
```

### 6. Iniciar o app

```bash
streamlit run main.py
```

O painel abre em `http://localhost:8501`. Rode sempre os comandos de dentro da pasta `datapilot`, porque os caminhos dos arquivos são relativos a ela.

---

## 💬 Exemplos de perguntas para o chat

- Qual foi a receita total?
- Qual é o ticket médio?
- Qual a taxa de cancelamento?
- Em qual mês a receita foi maior?

---

## ⚠️ Limitações

- **Memória não persistente:** o histórico do chat é apagado ao recarregar a página.
- **Contexto limitado:** a IA só conhece as métricas enviadas no prompt. Ela não vê as linhas do CSV, então não responde perguntas fora desses indicadores.
- **Modelo gratuito:** pode ficar lento, indisponível ou atingir limites de uso.
- **Dados de exemplo:** o `sales.csv` é um conjunto de dados de estudo. Parte das linhas foi gerada para completar o arquivo e seguir o padrão do original, então os números não representam vendas reais.

---

## 🔮 Próximos passos

- Persistir o histórico de conversas.
- Permitir que a IA consulte os dados por _function calling_ (tema abordado no curso).
- Adicionar mais métricas e filtros (cidade, canal, período).
- Criar testes automatizados para as funções de métricas.

---

## 🙏 Créditos

- Projeto desenvolvido como conclusão do curso **Dados com Python e IA**, da **[DIO](https://www.dio.me/)**.
- Orientações e conteúdo do especialista **Guilherme Carvalho**.
- Desenvolvido por **[Jaíne do Prado]**.

---

## 📄 Licença

Projeto educacional, sem fins comerciais.