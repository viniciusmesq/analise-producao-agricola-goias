import sys
import os
import requests
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Puxa as variáveis sensíveis do arquivo .env 
load_dotenv()

# Ajusta o output para UTF-8 para garantir que os prints saiam limpos no terminal
sys.stdout.reconfigure(encoding='utf-8')

print("🚀 Iniciando pipeline de ETL para a base de Goiás...")

# Consome a API do IBGE (Tabela 1613 - Lavouras Permanentes) filtrando UF 52 (Goiás) e o range de anos
url = "https://servicodados.ibge.gov.br/api/v3/agregados/1613/periodos/2022,2023,2024/variaveis/214,215,216?localidades=N3[52]&classificacao=82[all]"

resposta = requests.get(url)

# Checa se o request bateu com sucesso na ponta do IBGE
if resposta.status_code == 200:
    dados_brutos = resposta.json()
    tabelas_variaveis = []
    
    print("🔄 Varrendo o JSON para normalizar as métricas...")
    for item in dados_brutos:
        nome_da_metrica = item['variavel']
        for resultado in item['resultados']:
            cat_dict = resultado['classificacoes'][0]['categoria']
            nome_produto = list(cat_dict.values())[0]
            
            # Transforma a estrutura aninhada de séries em um dataframe plano
            lista_series = resultado['series']
            df_temp = pd.json_normalize(lista_series)
            
            # Amarro o contexto do produto e da métrica em cada linha
            df_temp['metrica'] = nome_da_metrica
            df_temp['produto_agricola'] = nome_produto
            tabelas_variaveis.append(df_temp)
            
    # Junta todos os pedaços em um dataframe só 
    df = pd.concat(tabelas_variaveis, ignore_index=True)
    
    # Dá o unpivot nas colunas de anos para deixar a tabela no formato vertical 
    df_unido = pd.melt(
        df,
        id_vars=['localidade.id', 'localidade.nivel.nome', 'metrica', 'produto_agricola'],
        value_vars=['serie.2022', 'serie.2023', 'serie.2024'],
        var_name='ano_referencia',
        value_name='valor_medido'
    )
    
    # Limpa o lixo do prefixo nas strings dos anos
    df_unido['ano_referencia'] = df_unido['ano_referencia'].str.replace('serie.', '', regex=False)
    
    print(f"\n🚀 DataFrame processado! Volume gerado: {len(df_unido)} linhas.")
    
    print("\n💾 Montando a string de conexão com o PostgreSQL...")
    
    # Recupera as credenciais protegidas via ambiente
    usuario = os.getenv("DB_USER")
    senha = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    porta = os.getenv("DB_PORT")
    banco = os.getenv("DB_NAME")
    
    try:
        conexao_str = f"postgresql+psycopg2://{usuario}:{senha}@{host}:{porta}/{banco}"
        engine = create_engine(conexao_str)
        
        # cria o dataframe consolidado no banco relacional postgres
        df_unido.to_sql(
            name="fato_producao_agricola",
            con=engine,
            if_exists="replace",
            index=False
        )
        
        print("✅ Pipeline concluída com sucesso! Carga gravada no banco.")
        
    except Exception as erro:
        print(f"\n❌ Falha na etapa de persistência do banco:")
        print(erro)

else:
    print(f"❌ O endpoint do IBGE falhou. Status code: {resposta.status_code}")