import streamlit as st
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta
from tools.db_manager import init_db, insert_expense, get_expenses_by_month, get_all_expenses, get_all_categories, delete_expense, update_expense, get_cumulative_trend_data

st.set_page_config(page_title="Dashboard Financeiro B.L.A.S.T.", layout="wide")

# Inicializa o banco de dados e a tabela caso não existam
init_db()

# --- CACHE WRAPPERS OVER DB MANAGER ---
@st.cache_data(ttl=300)
def fetch_all_categories():
    return get_all_categories()

@st.cache_data(ttl=300)
def fetch_expenses_by_month(year: int, month: int):
    return get_expenses_by_month(year, month)

@st.cache_data(ttl=300)
def fetch_all_expenses():
    return get_all_expenses()

@st.cache_data(ttl=300)
def fetch_cumulative_trend_data(year: int, month: int):
    return get_cumulative_trend_data(year, month)

# --- MAIN DASHBOARD: Lógica de Exibição ---
st.title("Dashboard de Despesas (A.N.T. Architecture)")

# --- FILTRO TEMPORAL GLOBAL ---
agora = datetime.now()
meses_nomes = {1:"Janeiro", 2:"Fevereiro", 3:"Março", 4:"Abril", 5:"Maio", 6:"Junho", 7:"Julho", 8:"Agosto", 9:"Setembro", 10:"Outubro", 11:"Novembro", 12:"Dezembro"}
anos_disponiveis = list(range(2020, 2031))

st.markdown("### Selecione o Período")
col_filt_1, col_filt_2 = st.columns(2)
with col_filt_1:
    mes_selecionado = st.selectbox("Mês de Referência", options=list(meses_nomes.keys()), format_func=lambda x: meses_nomes[x], index=agora.month - 1)
with col_filt_2:
    ano_selecionado = st.selectbox("Ano de Referência", options=anos_disponiveis, index=anos_disponiveis.index(agora.year))

# Calcula mês selecionado e mês anterior com base no filtro
data_selecionada = datetime(ano_selecionado, mes_selecionado, 1)
data_mes_anterior = data_selecionada - relativedelta(months=1)

mes_atual = data_selecionada.month
ano_atual = data_selecionada.year
mes_anterior = data_mes_anterior.month
ano_anterior = data_mes_anterior.year

tab_dashboard, tab_gerenciar = st.tabs(["Dashboard", "Gerenciar Lançamentos"])

with tab_dashboard:
    # --- ÁREA DE INSERÇÃO DE DADOS (COLUNAS) ---
    st.markdown("### Lançamentos Rápidos")
    col_receitas, col_despesas = st.columns(2)
    
    agora_input = datetime.now()
    
    # Função auxiliar para renderizar ambos os formulários mantendo DRY
    def render_form(tipo, col):
        with col:
            with st.form(f"form_{tipo.lower()}", clear_on_submit=True):
                st.markdown(f"#### {'📈 Nova Receita' if tipo == 'Receita' else '📉 Nova Despesa'}")
                data_input = st.date_input(f"Data ({tipo})", value=agora_input.date())
                
                usar_horario = st.checkbox(f"Definir horário específico ({tipo})")
                if usar_horario:
                    hora_input = st.time_input(f"Hora ({tipo})", value=agora_input.time())
                    data_hora_final = f"{data_input} {hora_input.strftime('%H:%M:%S')}"
                else:
                    data_hora_final = f"{data_input} 00:00:00"
                
                valor = st.number_input(f"Valor R$ ({tipo})", min_value=0.01, format="%.2f")
                extraordinario_bool = st.checkbox(f"Transação Extraordinária ({tipo})")
                extraordinario_val = 1 if extraordinario_bool else 0
                
                categoria_geral = st.selectbox(f"Categoria Geral ({tipo})", ["Casa", "Pessoal", "Familiar", "Rendimentos"])
                
                cat_esp_opcoes = fetch_all_categories()
                categoria_especifica_selecionada = st.selectbox(f"Categoria Específica ({tipo})", cat_esp_opcoes)
                if categoria_especifica_selecionada == "Adicionar nova...":
                    categoria_especifica = st.text_input(f"Nova Categoria ({tipo})")
                else:
                    categoria_especifica = categoria_especifica_selecionada
                    
                tipo_pagamento = st.radio(f"Modo ({tipo})", ["Cartão", "Pix", "Dinheiro", "Transferência"], horizontal=True)
                descricao = st.text_input(f"Descrição ({tipo})")
                
                submit = st.form_submit_button("Efetuar lançamento")
                
                if submit:
                    if categoria_especifica_selecionada == "Adicionar nova..." and not categoria_especifica.strip():
                        st.error("Digite o nome da categoria específica.")
                    else:
                        try:
                            insert_expense(
                                valor=valor, 
                                categoria_geral=categoria_geral, 
                                categoria_especifica=categoria_especifica, 
                                tipo_pagamento=tipo_pagamento, 
                                origem="Manual_App", 
                                descricao=descricao, 
                                dt=data_hora_final,
                                tipo_transacao=tipo,
                                extraordinario=extraordinario_val
                            )
                            st.cache_data.clear()
                            st.success(f"{tipo} lançada com sucesso!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Erro: {e}")
    
    render_form("Receita", col_receitas)
    render_form("Despesa", col_despesas)
    
    st.divider()

    # Buscando dados via SOPs CACheados
    df_atual = fetch_expenses_by_month(ano_atual, mes_atual)
    df_anterior = fetch_expenses_by_month(ano_anterior, mes_anterior)
    
    # Filtra apenas despesas e exclui as extraordinárias para as métricas de comparação de Padrão de Vida
    def calc_gasto_padrao(df):
        if not df.empty and 'tipo_transacao' in df.columns and 'extraordinario' in df.columns:
            return df[(df['tipo_transacao'] == 'Despesa') & (df['extraordinario'] == 0)]['valor'].sum()
        elif not df.empty:
            return df['valor'].sum()
        return 0.0

    gasto_atual = calc_gasto_padrao(df_atual)
    gasto_anterior = calc_gasto_padrao(df_anterior)
    
    # Rendimentos (Receitas) Totais do Mês
    receita_atual = df_atual[df_atual['tipo_transacao'] == 'Receita']['valor'].sum() if (not df_atual.empty and 'tipo_transacao' in df_atual.columns) else 0.0
    
    # --- LÓGICA DE CORES E ALERTAS ---
    delta_percentage = 0.0
    if gasto_anterior > 0:
        delta_percentage = ((gasto_atual - gasto_anterior) / gasto_anterior) * 100
    elif gasto_atual > 0:
        delta_percentage = float('inf')
    else:
        delta_percentage = 0.0
    
    if gasto_atual < gasto_anterior:
        cor_texto = "#28a745" # Verde Escuro
        status_icon = "📉"
    elif gasto_atual == gasto_anterior:
        cor_texto = "#007bff" # Azul
        status_icon = "➖"
    elif delta_percentage <= 5.0:
        cor_texto = "#ffc107" # Amarelo/Dourado
        status_icon = "⚠️"
    else:
        cor_texto = "#dc3545" # Vermelho
        status_icon = "🚨"
    
    # Métricas Visuais
    col_m1, col_m2 = st.columns(2)
    
    with col_m1:
        st.markdown(f"### Despesas Padronizadas ({mes_atual:02d}/{ano_atual})")
        st.markdown(f"<h2 style='color: {cor_texto};'>{status_icon} R$ {gasto_atual:,.2f}</h2>", unsafe_allow_html=True)
        if gasto_anterior > 0:
            st.caption(f"Variação de {delta_percentage:+.2f}% em relação ao mês anterior.")
        elif gasto_atual > 0:
            st.caption("Aumento infinito (sem gastos no mês anterior).")
    
    with col_m2:
        st.markdown(f"### Receitas do Mês")
        st.markdown(f"<h2 style='color: #28a745;'>📈 R$ {receita_atual:,.2f}</h2>", unsafe_allow_html=True)
        if receita_atual > 0:
            saldo = receita_atual - df_atual[df_atual['tipo_transacao'] == 'Despesa']['valor'].sum()
            cor_saldo = "#28a745" if saldo >= 0 else "#dc3545"
            st.caption(f"Saldo Geral: <strong style='color:{cor_saldo}'>R$ {saldo:,.2f}</strong>", unsafe_allow_html=True)
            
    st.divider()
    
    # --- HISTÓRICO DE 6 MESES ---
    st.subheader("Histórico de Despesas (Últimos 6 Meses)")
    
    historico_dados = []
    # Loop reverso dos últimos 6 meses (de trás para frente: índice 5 (mais antigo) ao 0 (atual))
    for i in range(5, -1, -1):
        dt_ref = data_selecionada - relativedelta(months=i)
        df_mes = fetch_expenses_by_month(dt_ref.year, dt_ref.month)
        total_mes = calc_gasto_padrao(df_mes)
        historico_dados.append({
            "Mês": f"{dt_ref.year}-{dt_ref.month:02d}",
            "Total_Gasto_R$": total_mes
        })
    
    df_historico = pd.DataFrame(historico_dados)
    st.bar_chart(data=df_historico, x="Mês", y="Total_Gasto_R$", use_container_width=True)
    
    st.divider()
    
    # --- GRÁFICO DE TENDÊNCIA ACUMULATIVA (POSICIONADO NA PARTE INFERIOR) ---
    st.subheader("Análise de Evolução e Tendência Acumulativa (Despesas)")
    df_trend = fetch_cumulative_trend_data(ano_selecionado, mes_selecionado)
    if not df_trend.empty:
        if 'Tendência Histórica (S/ Extra)' in df_trend.columns:
            st.caption("A linha de Tendência reflete a média histórica de gastos, excluindo anomalias (Base >= 3 meses distintos contendo registros).")
            # Usa a cor padrão para a evolução e uma cor atenuada para a tendência.
            st.line_chart(df_trend, use_container_width=True)
        else:
            st.caption("A linha central de tendência requer ao menos 3 meses distintos registrados no banco de dados para ser calculada. Exibindo apenas evolução em tempo real do mês.")
            st.line_chart(df_trend, use_container_width=True)
    else:
        st.info("Não há dados registrados referentes a despesas no mês selecionado.")

with tab_gerenciar:
    st.header(f"Lançamentos - {meses_nomes[mes_selecionado]} de {ano_selecionado}")
    df_manage = fetch_expenses_by_month(ano_selecionado, mes_selecionado)
    
    if not df_manage.empty:
        with st.form("edicao_inline"):
            st.caption("Edite valores diretamente na tabela. Selecione e delete linhas usando o teclado se desejado. Clique em 'Salvar Alterações e Exclusões' para enviar ao banco.")
            
            edited_df = st.data_editor(
                df_manage,
                use_container_width=True,
                num_rows="dynamic",
                disabled=["id", "origem"],
                key="editor_crud"
            )
            
            submit_edits = st.form_submit_button("Salvar Alterações e Exclusões 💾")
            
            if submit_edits:
                has_changes = False
                # Handle Deletions
                original_ids = set(df_manage['id'])
                edited_ids = set(edited_df['id'])
                deleted_ids = original_ids - edited_ids
                
                for del_id in deleted_ids:
                    delete_expense(int(del_id))
                    has_changes = True
                
                # Handle Edits
                for _, row in edited_df.iterrows():
                    orig_row = df_manage[df_manage['id'] == row['id']]
                    if not orig_row.empty:
                        orig = orig_row.iloc[0]
                        updates = {}
                        for col in ['data_hora', 'valor', 'categoria_geral', 'categoria_especifica', 'tipo_pagamento', 'descricao', 'tipo_transacao', 'extraordinario']:
                            # Using str cast for comparison to handle pandas nulls or slight datatype differences safely occasionally
                            if col in row and str(row[col]) != str(orig[col]) and pd.notna(row[col]):
                                updates[col] = row[col]
                        if updates:
                            update_expense(int(row['id']), updates)
                            has_changes = True
                            
                if has_changes:
                    st.cache_data.clear()
                    st.success("Alterações efetuadas com sucesso!")
                    st.rerun()
                else:
                    st.info("Nenhuma modificação detectada.")
    else:
        st.info("Não há lançamentos para o mês selecionado.")
