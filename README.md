# Pipeline de Produção Agrícola em Goiás (IBGE)

Pipeline de ETL desenvolvida em Python para extração de dados da API do IBGE (Tabela 1613 - Produção Agrícola Municipal / Lavouras Permanentes), processamento estrutural com Pandas e carga automatizada em um banco de dados relacional PostgreSQL.

## 🛠️ Tecnologias Utilizadas
* **Python** (Requests, Pandas)
* **SQLAlchemy** (Conexão e persistência relacional)
* **API do IBGE** (Fontes de dados abertos)
* **PostgreSQL** (Armazenamento e modelagem da Fato)
* **python-dotenv** (Gestão segura de variáveis de ambiente)

## 🔄 Fluxo do Pipeline (ETL)
1. **Extração:** Requisição GET na API do IBGE filtrando o estado de Goiás (UF 52) para os anos de referência (2022 a 2024) com métricas de quantidade, valor e área colhida.
2. **Transformação:** Varredura na árvore JSON, normalização tabular (normalization), unpivoting de colunas temporais para formato vertical via `pd.melt` e limpeza de strings.
3. **Carga:** Conexão via SQLAlchemy Engine e persistência em lote para a tabela relacional no PostgreSQL.

## ⚙️ Como Executar Localmente

1. Clone o repositório:
   ```bash
   git clone [https://github.com/viniciusmesq/analise-producao-agricola-goias.git](https://github.com/viniciusmesq/analise-producao-agricola-goias.git)
