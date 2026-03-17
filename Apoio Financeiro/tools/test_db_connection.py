import sqlite3
import os

def test_local_connection():
    print("Iniciando Teste B.L.A.S.T. Local - Conexão SQLite")
    
    # 1. Define o caminho do banco de dados e cria a pasta se não existir
    db_folder = "database"
    if not os.path.exists(db_folder):
        os.makedirs(db_folder)
        print(f"Pasta '{db_folder}' criada com sucesso.")
    else:
        print(f"Pasta '{db_folder}' já existe.")
        
    db_path = os.path.join(db_folder, "financas.db")
    
    try:
        # 2. Conecta ao banco (cria o arquivo se não existir)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print(f"Conexão com '{db_path}' estabelecida.")
        
        # 3. Cria uma tabela temporária de teste
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teste_conexao (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mensagem TEXT NOT NULL
            )
        ''')
        print("Tabela 'teste_conexao' verificada/criada.")
        
        # 4. Insere a frase de teste
        frase_teste = "Teste B.L.A.S.T. Local"
        cursor.execute("INSERT INTO teste_conexao (mensagem) VALUES (?)", (frase_teste,))
        
        # Salva a transação
        conn.commit()
        print(f"Frase inserida: '{frase_teste}'")
        
        # 5. Lê a informação de volta
        cursor.execute("SELECT * FROM teste_conexao ORDER BY id DESC LIMIT 1")
        resultado = cursor.fetchone()
        
        if resultado:
            print(f"\nSucesso! Leitura do banco: {resultado}")
        else:
            print("\nErro: Nenhum dado retornado após inserção.")
            
    except sqlite3.Error as e:
        print(f"\nErro no banco de dados SQLite: {e}")
    finally:
        # Fecha a conexão
        if 'conn' in locals() and conn:
            conn.close()
            print("Conexão fechada.")

if __name__ == "__main__":
    test_local_connection()
