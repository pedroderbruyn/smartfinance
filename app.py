import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# 1. CONFIGURAÇÕES DA PÁGINA (Deve ser o primeiro comando Streamlit)
st.set_page_config(
    page_title="Finanças Pro | Dashboard Pessoal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Carrega variáveis de ambiente (.env)
load_dotenv()

# 2. SISTEMA DE CONEXÃO COM BANCO DE DADOS (Postgres com Fallback Inteligente para SQLite)
@st.cache_resource
def inicializar_conexao():
    """
    Tenta conectar ao PostgreSQL. 
    Se falhar, cria e retorna uma conexão SQLite local para fins de demonstração (Ideal para Portfólio!).
    """
    db_user = os.getenv("DB_USER")
    db_pass = os.getenv("DB_PASS")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")
    
    if all([db_user, db_pass, db_host, db_port, db_name]):
        try:
            url = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
            engine = create_engine(url)
            # Testa a conexão
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            st.sidebar.success("🔌 Conectado ao PostgreSQL!")
            return engine, "PostgreSQL"
        except Exception as e:
            st.sidebar.warning("⚠️ Falha ao conectar ao Postgres. Usando SQLite local demonstrativo.")
            
    # Fallback para SQLite local
    engine = create_engine("sqlite:///financas_demo.db")
    criar_banco_demo(engine)
    st.sidebar.info("💾 Usando Banco de Dados Local SQLite (Demonstração)")
    return engine, "SQLite"

def criar_banco_demo(engine):
    """Cria tabelas temporárias e popula com dados caso o usuário utilize o modo demonstração SQLite."""
    with engine.connect() as conn:
        # Criação das tabelas
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(50) UNIQUE,
                tipo VARCHAR(10),
                limite_mensal NUMERIC(10,2) DEFAULT 0.00
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS contas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(50) UNIQUE,
                tipo_conta VARCHAR(20)
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS transacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data DATE,
                descricao VARCHAR(100),
                valor NUMERIC(10,2),
                categoria_id INT,
                conta_id INT,
                status VARCHAR(10),
                FOREIGN KEY(categoria_id) REFERENCES categorias(id),
                FOREIGN KEY(conta_id) REFERENCES contas(id)
            )
        """))
        conn.commit()

        # Verifica se já está populado
        res = conn.execute(text("SELECT COUNT(*) FROM categorias")).fetchone()[0]
        if res == 0:
            # Popular Categorias
            conn.execute(text("INSERT INTO categorias (nome, tipo, limite_mensal) VALUES ('Salário', 'Receita', 0)"))
            conn.execute(text("INSERT INTO categorias (nome, tipo, limite_mensal) VALUES ('Investimentos', 'Receita', 0)"))
            conn.execute(text("INSERT INTO categorias (nome, tipo, limite_mensal) VALUES ('Alimentação', 'Despesa', 900.00)"))
            conn.execute(text("INSERT INTO categorias (nome, tipo, limite_mensal) VALUES ('Moradia', 'Despesa', 1800.00)"))
            conn.execute(text("INSERT INTO categorias (nome, tipo, limite_mensal) VALUES ('Transporte', 'Despesa', 400.00)"))
            conn.execute(text("INSERT INTO categorias (nome, tipo, limite_mensal) VALUES ('Lazer', 'Despesa', 500.00)"))
            
            # Popular Contas
            conn.execute(text("INSERT INTO contas (nome, tipo_conta) VALUES ('Conta Corrente Itaú', 'Corrente')"))
            conn.execute(text("INSERT INTO contas (nome, tipo_conta) VALUES ('Nubank Crédito', 'Crédito')"))
            conn.execute(text("INSERT INTO contas (nome, tipo_conta) VALUES ('Reserva de Emergência', 'Poupança')"))
            
            # Popular Transações (Gerando histórico fictício de 90 dias)
            hoje = datetime.now().date()
            transacoes_demo = [
                # Mês Passado
                (hoje - timedelta(days=45), "Salário Mensal", 5500.00, 1, 1, "Efetivado"),
                (hoje - timedelta(days=42), "Aluguel e Condomínio", -1500.00, 4, 1, "Efetivado"),
                (hoje - timedelta(days=40), "Supermercado Carrefour", -350.00, 3, 2, "Efetivado"),
                (hoje - timedelta(days=38), "Combustível Posto Shell", -150.00, 5, 2, "Efetivado"),
                (hoje - timedelta(days=35), "Cinema e Jantar", -180.00, 6, 2, "Efetivado"),
                (hoje - timedelta(days=32), "Rendimento CDB", 150.00, 2, 3, "Efetivado"),
                # Mês Atual
                (hoje - timedelta(days=15), "Salário Mensal", 5500.00, 1, 1, "Efetivado"),
                (hoje - timedelta(days=12), "Aluguel e Condomínio", -1500.00, 4, 1, "Efetivado"),
                (hoje - timedelta(days=10), "Supermercado Pão de Açúcar", -420.50, 3, 2, "Efetivado"),
                (hoje - timedelta(days=8), "Uber viagem", -45.00, 5, 2, "Efetivado"),
                (hoje - timedelta(days=5), "Assinatura Netflix", -55.90, 6, 2, "Efetivado"),
                (hoje - timedelta(days=2), "Rendimento CDB", 165.00, 2, 3, "Efetivado"),
                (hoje - timedelta(days=1), "Almoço de Negócios", -85.00, 3, 1, "Pendente")
            ]
            for t in transacoes_demo:
                conn.execute(text("""
                    INSERT INTO transacoes (data, descricao, valor, categoria_id, conta_id, status)
                    VALUES (:data, :desc, :val, :cat, :con, :stat)
                """), {"data": t[0], "desc": t[1], "val": t[2], "cat": t[3], "con": t[4], "stat": t[5]})
            
            conn.commit()

# Inicializa o banco de dados
engine, db_tipo = inicializar_conexao()

# 3. ESTILO CSS PERSONALIZADO (Para dar um visual Premium de Portfólio)
st.markdown("""
    <style>
    .main {
        background-color: #f8fafc;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        border-left: 5px solid #6366f1;
        margin-bottom: 15px;
    }
    .metric-value {
        font-size: 28px;
        font-weight: bold;
        color: #1e293b;
    }
    .metric-label {
        font-size: 14px;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    </style>
""", unsafe_allow_html=True)

# 4. LEITURA DE DADOS VIA PANDAS
query_principal = """
    SELECT 
        t.id, 
        t.data, 
        t.descricao, 
        t.valor, 
        t.status,
        c.nome as categoria,
        c.tipo as tipo_categoria,
        c.limite_mensal,
        co.nome as conta
    FROM transacoes t
    LEFT JOIN categorias c ON t.categoria_id = c.id
    LEFT JOIN contas co ON t.conta_id = co.id
    ORDER BY t.data DESC
"""

@st.fragment
def carregar_dataframe():
    with engine.connect() as conn:
        df = pd.read_sql_query(query_principal, conn)
    df['data'] = pd.to_datetime(df['data'])
    return df

df_transacoes = carregar_dataframe()

# 5. SIDEBAR (FILTROS E CONTROLE DE ENTRADA)
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=80)
st.sidebar.title("Navegação & Filtros")

# Filtro de Data
min_date = df_transacoes['data'].min().date() if not df_transacoes.empty else datetime.now().date()
max_date = df_transacoes['data'].max().date() if not df_transacoes.empty else datetime.now().date()
data_inicio, data_fim = st.sidebar.date_input("Período de Análise", [min_date, max_date])

# Filtro de Categoria
categorias_disponiveis = ["Todas"] + sorted(df_transacoes['categoria'].dropna().unique().tolist())
categoria_selecionada = st.sidebar.selectbox("Filtrar por Categoria", categorias_disponiveis)

# Aplicando Filtros ao DataFrame
df_filtrado = df_transacoes[
    (df_transacoes['data'].dt.date >= data_inicio) & 
    (df_transacoes['data'].dt.date <= data_fim)
]
if categoria_selecionada != "Todas":
    df_filtrado = df_filtrado[df_filtrado['categoria'] == categoria_selecionada]

# 6. HEADER DO DASHBOARD
st.title("📊 Finanças Pessoais Inteligentes")
st.markdown("Um projeto de portfólio desenvolvido com **Python, PostgreSQL, SQLAlchemy & Streamlit**.")

# 7. CARDS DE KPI (MÉTRICAS DE NEGÓCIO)
receitas = df_filtrado[df_filtrado['valor'] > 0]['valor'].sum()
despesas = df_filtrado[df_filtrado['valor'] < 0]['valor'].sum()
saldo_liquido = receitas + despesas # Despesas já são negativas no banco de dados
taxa_poupanca = ((receitas - abs(despesas)) / receitas * 100) if receitas > 0 else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: #10b981;">
        <div class="metric-label">Total Receitas</div>
        <div class="metric-value" style="color: #10b981;">R$ {receitas:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: #ef4444;">
        <div class="metric-label">Total Despesas</div>
        <div class="metric-value" style="color: #ef4444;">R$ {abs(despesas):,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    cor_saldo = "#10b981" if saldo_liquido >= 0 else "#ef4444"
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: {cor_saldo};">
        <div class="metric-label">Saldo Líquido</div>
        <div class="metric-value" style="color: {cor_saldo};">R$ {saldo_liquido:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    cor_taxa = "#10b981" if taxa_poupanca > 20 else "#f59e0b"
    st.markdown(f"""
    <div class="metric-card" style="border-left-color: {cor_taxa};">
        <div class="metric-label">Taxa de Poupança</div>
        <div class="metric-value" style="color: {cor_taxa};">{taxa_poupanca:.1f}%</div>
    </div>
    """, unsafe_allow_html=True)

# 8. VISUALIZAÇÕES GRÁFICAS (PLOTLY)
st.markdown("### 📈 Análise de Desempenho")

g1, g2 = st.columns([2, 1])

with g1:
    # Gráfico de evolução mensal ou diária de Receitas vs Despesas
    df_agrupado = df_filtrado.copy()
    df_agrupado['Mes_Ano'] = df_agrupado['data'].dt.to_period('M').astype(str)
    
    # Criar colunas separadas para Receitas e Despesas
    df_agrupado['Receita'] = df_agrupado['valor'].apply(lambda x: x if x > 0 else 0)
    df_agrupado['Despesa'] = df_agrupado['valor'].apply(lambda x: abs(x) if x < 0 else 0)
    
    df_chart = df_agrupado.groupby('Mes_Ano')[['Receita', 'Despesa']].sum().reset_index()
    
    fig_evolucao = go.Figure()
    fig_evolucao.add_trace(go.Bar(
        x=df_chart['Mes_Ano'], y=df_chart['Receita'],
        name='Receitas', marker_color='#10b981'
    ))
    fig_evolucao.add_trace(go.Bar(
        x=df_chart['Mes_Ano'], y=df_chart['Despesa'],
        name='Despesas', marker_color='#ef4444'
    ))
    
    fig_evolucao.update_layout(
        title="Fluxo de Caixa Mensal (Receitas vs Despesas)",
        barmode='group',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_evolucao, use_container_width=True)

with g2:
    # Gráfico de Rosca de Despesas por Categoria
    df_despesas = df_filtrado[df_filtrado['valor'] < 0]
    df_despesas_cat = df_despesas.groupby('categoria')['valor'].sum().abs().reset_index()
    
    fig_rosca = px.pie(
        df_despesas_cat, 
        values='valor', 
        names='categoria', 
        hole=0.4,
        title="Despesas por Categoria",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig_rosca.update_layout(showlegend=False)
    st.plotly_chart(fig_rosca, use_container_width=True)

# 9. SEÇÃO DE CRUD (INSERÇÃO DE NOVA TRANSAÇÃO)
st.markdown("---")
st.markdown("### ➕ Nova Transação (Operação de Escrita SQL)")

with st.form("form_transacao", clear_on_submit=True):
    col_f1, col_f2, col_f3 = st.columns(3)
    
    with col_f1:
        nova_data = st.date_input("Data da Transação", datetime.now())
        nova_descricao = st.text_input("Descrição", placeholder="Ex: Supermercado")
    
    with col_f2:
        # Carrega categorias dinamicamente do banco para o Selectbox
        with engine.connect() as conn:
            cats = pd.read_sql_query("SELECT id, nome FROM categorias", conn)
            contas_df = pd.read_sql_query("SELECT id, nome FROM contas", conn)
            
        categoria_opt = st.selectbox("Categoria", cats['nome'].tolist())
        conta_opt = st.selectbox("Conta / Origem", contas_df['nome'].tolist())
        
    with col_f3:
        novo_valor = st.number_input("Valor (Positivo para Receitas, Negativo para Despesas)", step=10.00)
        novo_status = st.selectbox("Status", ["Efetivado", "Pendente"])
        
    submit = st.form_submit_button("Registrar Transação")
    
    if submit:
        if nova_descricao and novo_valor != 0:
            try:
                # Recuperar IDs selecionados
                id_categoria = int(cats[cats['nome'] == categoria_opt]['id'].values[0])
                id_conta = int(contas_df[contas_df['nome'] == conta_opt]['id'].values[0])
                
                query_insert = text("""
                    INSERT INTO transacoes (data, descricao, valor, categoria_id, conta_id, status)
                    VALUES (:data, :desc, :val, :cat, :con, :stat)
                """)
                
                with engine.connect() as conn:
                    conn.execute(query_insert, {
                        "data": nova_data,
                        "desc": nova_descricao,
                        "val": novo_valor,
                        "cat": id_categoria,
                        "con": id_conta,
                        "stat": novo_status
                    })
                    conn.commit()
                st.success("🎉 Transação gravada com sucesso no banco de dados!")
                st.rerun() # Atualiza a UI para renderizar o novo dado inserido
            except Exception as e:
                st.error(f"Erro ao salvar no banco: {e}")
        else:
            st.warning("Por favor, preencha todos os campos obrigatórios (Descrição e Valor diferente de 0).")

# 10. TABELA DE DETALHAMENTO (Com filtros interativos nativos do Streamlit)
st.markdown("### 📋 Extrato de Transações Recentes")
st.dataframe(
    df_filtrado[['data', 'descricao', 'categoria', 'conta', 'valor', 'status']], 
    use_container_width=True,
    column_config={
        "valor": st.column_config.NumberColumn("Valor (R$)", format="R$ %.2f"),
        "data": st.column_config.DateColumn("Data", format="DD/MM/YYYY")
    }
)