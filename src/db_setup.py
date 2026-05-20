import os
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Carrega variáveis de ambiente do .env
load_dotenv()

def obter_url_conexao():
    """Valida as credenciais do .env e monta a string de conexão do PostgreSQL."""
    db_user = os.getenv("DB_USER")
    db_pass = os.getenv("DB_PASS")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")
    
    if not all([db_user, db_pass, db_host, db_port, db_name]):
        print("❌ Erro: Algumas variáveis de ambiente estão faltando no seu arquivo .env!")
        print("Verifique se as variáveis DB_USER, DB_PASS, DB_HOST, DB_PORT e DB_NAME estão preenchidas.")
        sys.exit(1)
        
    return f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"

def inicializar_banco():
    url = obter_url_conexao()
    print(f"🔄 Tentando conectar ao PostgreSQL no host '{os.getenv('DB_HOST')}'...")
    
    try:
        engine = create_engine(url)
        # Testando a conexão antes de prosseguir
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("🔌 Conectado com sucesso ao PostgreSQL!")
    except Exception as e:
        print("❌ Falha crítica de conexão. O PostgreSQL está rodando?")
        print(f"Detalhes do erro: {e}")
        sys.exit(1)

    print("\n🔨 Iniciando criação das tabelas no schema...")
    
    # Queries SQL para criação do Schema
    schema_queries = [
        # 1. Tabela de Categorias
        """
        CREATE TABLE IF NOT EXISTS categorias (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(50) NOT NULL UNIQUE,
            tipo VARCHAR(10) CHECK (tipo IN ('Receita', 'Despesa')) NOT NULL,
            limite_mensal NUMERIC(10, 2) DEFAULT 0.00
        );
        """,
        # 2. Tabela de Contas
        """
        CREATE TABLE IF NOT EXISTS contas (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(50) NOT NULL UNIQUE,
            tipo_conta VARCHAR(20) CHECK (tipo_conta IN ('Corrente', 'Poupança', 'Crédito', 'Dinheiro')) NOT NULL
        );
        """,
        # 3. Tabela de Transações
        """
        CREATE TABLE IF NOT EXISTS transacoes (
            id SERIAL PRIMARY KEY,
            data DATE NOT NULL,
            descricao VARCHAR(100) NOT NULL,
            valor NUMERIC(10, 2) NOT NULL,
            categoria_id INT REFERENCES categorias(id) ON DELETE SET NULL,
            conta_id INT REFERENCES contas(id) ON DELETE CASCADE,
            status VARCHAR(10) CHECK (status IN ('Efetivado', 'Pendente')) DEFAULT 'Efetivado',
            data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    ]

    with engine.begin() as conn:  # Usando transaction context (se falhar uma query, faz rollback de tudo)
        for i, query in enumerate(schema_queries, 1):
            conn.execute(text(query))
            print(f"   [OK] Tabela {i}/3 criada.")

    print("\n🌱 Populando tabelas com dados de demonstração (Seed)...")
    
    # Script para popular dados padrão
    with engine.begin() as conn:
        # Verifica se já existem dados para evitar duplicidade
        total_cats = conn.execute(text("SELECT COUNT(*) FROM categorias")).fetchone()[0]
        if total_cats == 0:
            # Categorias
            conn.execute(text("""
                INSERT INTO categorias (nome, tipo, limite_mensal) VALUES
                ('Salário', 'Receita', 0),
                ('Investimentos', 'Receita', 0),
                ('Alimentação', 'Despesa', 900.00),
                ('Moradia', 'Despesa', 1800.00),
                ('Transporte', 'Despesa', 400.00),
                ('Lazer', 'Despesa', 500.00)
            """))
            print("   [OK] Categorias inseridas.")
            
            # Contas
            conn.execute(text("""
                INSERT INTO contas (nome, tipo_conta) VALUES
                ('Conta Corrente Itaú', 'Corrente'),
                ('Nubank Crédito', 'Crédito'),
                ('Reserva de Emergência', 'Poupança')
            """))
            print("   [OK] Contas inseridas.")
            
            # Transações Iniciais
            conn.execute(text("""
                INSERT INTO transacoes (data, descricao, valor, categoria_id, conta_id, status) VALUES
                (CURRENT_DATE - INTERVAL '15 days', 'Salário Mensal', 5500.00, 1, 1, 'Efetivado'),
                (CURRENT_DATE - INTERVAL '12 days', 'Aluguel e Condomínio', -1500.00, 4, 1, 'Efetivado'),
                (CURRENT_DATE - INTERVAL '10 days', 'Supermercado Pão de Açúcar', -420.50, 3, 2, 'Efetivado'),
                (CURRENT_DATE - INTERVAL '8 days', 'Uber viagem', -45.00, 5, 2, 'Efetivado'),
                (CURRENT_DATE - INTERVAL '5 days', 'Assinatura Netflix', -55.90, 6, 2, 'Efetivado'),
                (CURRENT_DATE - INTERVAL '2 days', 'Rendimento CDB', 165.00, 2, 3, 'Efetivado'),
                (CURRENT_DATE - INTERVAL '1 day', 'Almoço de Negócios', -85.00, 3, 1, 'Pendente')
            """))
            print("   [OK] Transações iniciais inseridas.")
        else:
            print("   [INFO] O banco de dados já possui dados cadastrados. Seed pulado para evitar duplicidade.")

    print("\n🚀 Banco de dados PostgreSQL configurado e pronto para uso corporativo!")

if __name__ == "__main__":
    inicializar_banco()