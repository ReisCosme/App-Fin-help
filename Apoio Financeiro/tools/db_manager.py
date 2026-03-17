import sqlite3
import pandas as pd
from datetime import datetime
import os

# Define the absolute path to the database to ensure it's found when run from different directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FOLDER = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_FOLDER, "financas.db")

def _get_connection():
    """Gera uma nova conexão com o banco de dados SQLite."""
    if not os.path.exists(DB_FOLDER):
        os.makedirs(DB_FOLDER)
    return sqlite3.connect(DB_PATH)

def init_db():
    """Inicializa as tabelas do projeto de forma idempotente, se não existirem."""
    with _get_connection() as conn:
        cursor = conn.cursor()
        # Check for schema version (look for new column)
        cursor.execute("PRAGMA table_info(despesas)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if columns and 'tipo_transacao' not in columns:
            cursor.execute("DROP TABLE despesas")
            
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS despesas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_hora TEXT DEFAULT CURRENT_TIMESTAMP,
                valor REAL NOT NULL,
                categoria_geral TEXT NOT NULL,
                categoria_especifica TEXT NOT NULL,
                tipo_pagamento TEXT NOT NULL,
                descricao TEXT,
                origem TEXT NOT NULL,
                tipo_transacao TEXT NOT NULL DEFAULT 'Despesa',
                extraordinario INTEGER NOT NULL DEFAULT 0
            )
        ''')

# SOP: Expense Insertion Logic
def insert_expense(valor: float, categoria_geral: str, categoria_especifica: str, tipo_pagamento: str, origem: str = "App", descricao: str = "", dt: str = None, tipo_transacao: str = "Despesa", extraordinario: int = 0) -> int:
    """Insere um novo gasto e retorna o ID criado."""
    # Validação Básica
    if valor <= 0:
        raise ValueError("O valor deve ser maior que zero.")
    
    # Se não for passada uma data_hora, usamos a data_hora atual local
    if dt is None:
        dt = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    with _get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO despesas (data_hora, valor, categoria_geral, categoria_especifica, tipo_pagamento, descricao, origem, tipo_transacao, extraordinario)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (dt, valor, categoria_geral, categoria_especifica, tipo_pagamento, descricao, origem, tipo_transacao, extraordinario))
        return cursor.lastrowid

# SOP: Data Retrieval Logic
def get_all_expenses() -> pd.DataFrame:
    """Busca todas as despesas e as retorna num DataFrame (Pandas)."""
    with _get_connection() as conn:
        query = "SELECT * FROM despesas ORDER BY data_hora DESC"
        df = pd.read_sql_query(query, conn)
    return df

def get_expenses_by_month(year: int, month: int) -> pd.DataFrame:
    """Busca despesas para um determinado mês e ano exatos."""
    # Construindo a string do período 'YYYY-MM' (ex: '2026-03')
    period = f"{year}-{month:02d}%"
    
    with _get_connection() as conn:
        query = "SELECT * FROM despesas WHERE data_hora LIKE ?"
        df = pd.read_sql_query(query, conn, params=(period,))
    return df

def get_all_categories() -> list:
    """Retorna as categorias padrão somadas às categorias exclusivas inseridas pelo usuário."""
    default_categories = [
        "Luz", "Água", "Gasolina", "Seguro Carro", "Ajuda de custo", 
        "café da manhã", "Internet", "Celular Internet", "Adapta Gold IA", 
        "Gemini", "Microsoft", "YouTube", "Livelo", "Smiles", 
        "NE - IA", "Investidor 10", "Amazon Prime"
    ]
    
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(despesas)")
            columns = [info[1] for info in cursor.fetchall()]
            if 'categoria_especifica' in columns:
                cursor.execute("SELECT DISTINCT categoria_especifica FROM despesas WHERE categoria_especifica IS NOT NULL")
                custom_cats = [row[0] for row in cursor.fetchall()]
                for cat in custom_cats:
                    if cat not in default_categories:
                        default_categories.append(cat)
    except sqlite3.Error:
        pass
        
    default_categories.append("Adicionar nova...")
    return default_categories

def delete_expense(expense_id: int) -> bool:
    """Deleta um gasto usando o seu Identificador Único (ID)."""
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM despesas WHERE id = ?", (expense_id,))
            return cursor.rowcount > 0
    except sqlite3.Error:
        return False

def update_expense(expense_id: int, dados_atualizados: dict) -> bool:
    """Atualiza os campos de um gasto existente."""
    if not dados_atualizados:
        return False
        
    set_clause = ", ".join([f"{k} = ?" for k in dados_atualizados.keys()])
    values = list(dados_atualizados.values())
    values.append(expense_id)
    
    try:
        with _get_connection() as conn:
            cursor = conn.cursor()
            query = f"UPDATE despesas SET {set_clause} WHERE id = ?"
            cursor.execute(query, tuple(values))
            return cursor.rowcount > 0
    except sqlite3.Error:
        return False

def get_cumulative_trend_data(year: int, month: int) -> pd.DataFrame:
    """Gera dataframe para o gráfico de tendência acumulativa das Despesas."""
    with _get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM despesas WHERE tipo_transacao = 'Despesa'", conn)
        
    if df.empty:
        return pd.DataFrame()
        
    df['data_hora'] = pd.to_datetime(df['data_hora'])
    df['dia'] = df['data_hora'].dt.day
    df['mes'] = df['data_hora'].dt.month
    df['ano'] = df['data_hora'].dt.year
    
    # 1. Média Histórica (Meses anteriores, excluindo itens extraordinarios)
    meses_unicos_total = df[['ano', 'mes']].drop_duplicates()
    
    if len(meses_unicos_total) < 3:
        media_historica = None
    else:
        df_history = df[((df['ano'] < year) | ((df['ano'] == year) & (df['mes'] < month))) & (df['extraordinario'] == 0)]
        
        historico_mensal = []
        meses_unicos_historico = df_history[['ano', 'mes']].drop_duplicates()
        
        for _, row in meses_unicos_historico.iterrows():
            df_mes_hist = df_history[(df_history['ano'] == row['ano']) & (df_history['mes'] == row['mes'])]
            gasto_diario = df_mes_hist.groupby('dia')['valor'].sum().reindex(range(1, 32), fill_value=0.0)
            historico_mensal.append(gasto_diario.cumsum())
            
        if historico_mensal:
            media_historica = pd.DataFrame(historico_mensal).mean().fillna(0)
        else:
            media_historica = pd.Series([0.0]*31, index=range(1, 32))
        
    # 2. Gasto Mensal Atual (Soma todos os gastos reais do mês)
    df_atual = df[(df['ano'] == year) & (df['mes'] == month)]
    gasto_diario_atual = df_atual.groupby('dia')['valor'].sum().reindex(range(1, 32), fill_value=0.0)
    acumulado_atual = gasto_diario_atual.cumsum()
    
    hoje = datetime.now()
    if year == hoje.year and month == hoje.month:
        # Previne o gráfico de cair para 0 nos dias do futuro
        acumulado_atual.loc[hoje.day + 1:] = None 
        
    if media_historica is not None:
        df_trend = pd.DataFrame({
            'Dia': range(1, 32),
            'Gasto Acumulado Real': acumulado_atual.values,
            'Tendência Histórica (S/ Extra)': media_historica.values
        }).set_index('Dia')
    else:
        df_trend = pd.DataFrame({
            'Dia': range(1, 32),
            'Gasto Acumulado Real': acumulado_atual.values
        }).set_index('Dia')
    
    # Remove dias vazios no final se não for o mês corrente (tipo dia 31 em fevereiro)
    df_trend = df_trend.dropna(how='all')
    
    return df_trend

if __name__ == "__main__":
    print("Testando Inicialização e Funções db_manager.py localmente...")
    init_db()
    print("-> Banco e tabela despesas inicializados.")
    
    # Exemplo (comentado)
    # new_id = insert_expense(150.0, "Supermercado", descricao="Compras do Mês")
    # print(f"-> Gasto de teste criado com ID {new_id}")
    # df = get_all_expenses()
    # print("-> Total de Registros Encontrados:", len(df))
