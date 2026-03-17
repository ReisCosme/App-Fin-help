import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

def test_connection():
    st.title("Teste de Conexão: Streamlit & Google Sheets")
    st.write("Verificando protocolo B.L.A.S.T. - Camada de Integração")
    
    try:
        # Tenta estabelecer a conexão usando st.connection nativo
        conn = st.connection("gsheets", type=GSheetsConnection)
        
        st.info("Conexão iniciada. Tentando ler a planilha configurada...")
        
        # Tenta ler os dados da planilha
        df = conn.read()
        
        st.success("Conexão bem-sucedida! Dados lidos com sucesso da planilha:")
        st.dataframe(df)
        
    except Exception as e:
        st.error(f"Erro ao conectar ou ler a planilha: {e}")
        st.warning("Verifique se as credenciais estão corretas no `.streamlit/secrets.toml` e se a planilha foi compartilhada com o e-mail do Service Account.")

if __name__ == "__main__":
    test_connection()
