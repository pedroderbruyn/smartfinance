import os
from sqlalchemy import create_engine
import pandas as pd
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

def obter_conexao():
    """Cria e retorna o engine de conexão com o PostgreSQL usando SQLAlchemy."""
    usuario = os.getenv("DB_USER")
    senha = os.getenv("DB_PASS")
    host = os.getenv("DB_HOST")
    porta = os.getenv("DB_PORT")
    banco = os.getenv("DB_NAME")
    
    # URL de conexão no formato que o SQLAlchemy espera
    url_conexao = f"postgresql://{usuario}:{senha}@{host}:{porta}/{banco}"
    
    engine = create_engine(url_conexao)
    return engine

def carregar_dados(query: str) -> pd.DataFrame:
    """Executa uma query SQL e retorna os dados em um DataFrame do Pandas."""
    engine = obter_conexao()
    try:
        # Usa a conexão para ler o SQL direto para o Pandas
        with engine.connect() as conexao:
            df = pd.read_sql_query(query, conexao)
        return df
    except Exception as e:
        print(f"Erro ao executar a query: {e}")
        return pd.DataFrame()