import webview
import subprocess
import time
import os
import sys
import socket

def get_base_path():
    """Retorna o caminho base correto caso esteja rodando via PyInstaller (exe) ou script normal (.py)."""
    if getattr(sys, 'frozen', False):
        # Estamos num bundle PyInstaller
        return sys._MEIPASS
    # Estamos rodando como script normal
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_free_port():
    """Encontra uma porta TCP livre no sistema."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Binding na porta 0 diz ao SO para escolher uma livre aleatória
    s.bind(("", 0))
    port = s.getsockname()[1]
    s.close()
    return port

def start_streamlit_server(port):
    """Inicia o servidor do Streamlit em background numa porta específica."""
    print(f"Iniciando o servidor em background na porta {port}...")
    base_path = get_base_path()
    app_path = os.path.join(base_path, "app.py")
    
    # Oculta a janela de console do subprocess no Windows e cria um novo grupo de processo
    # para podermos matar a árvore inteira (Streamlit + filhos) depois.
    startupinfo = None
    creationflags = 0
    if os.name == 'nt':
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP

    # Prepara as variáveis de ambiente para garantir que a pasta raiz do projeto está no PYTHONPATH
    env = os.environ.copy()
    if 'PYTHONPATH' in env:
        env['PYTHONPATH'] = f"{base_path}{os.pathsep}{env['PYTHONPATH']}"
    else:
        env['PYTHONPATH'] = base_path

    # Inicia o processo do streamlit, garantindo que o diretório de trabalho (cwd) é a raiz do projeto
    process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", app_path, "--server.headless=True", "--global.developmentMode=False", f"--server.port={port}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        startupinfo=startupinfo,
        creationflags=creationflags,
        cwd=base_path,
        env=env
    )
    return process

def main():
    # 1. Encontra uma porta livre para fugir de "Zombies" antigos
    port = get_free_port()
    
    # 2. Inicia o Backend (Streamlit)
    streamlit_process = start_streamlit_server(port)
    
    # 3. Aguarda um momento para o servidor Streamlit iniciar de fato
    time.sleep(3) 
    
    # 4. Cria e Abre a Janela Nativa (Frontend) apontando pro Streamlit local dinâmico
    print("Abrindo a interface do aplicativo...")
    window = webview.create_window(
        "B.L.A.S.T. Dashboard Financeiro",
        f"http://localhost:{port}",
        width=1200, 
        height=800,
        min_size=(800, 600)
    )
    
    # Inicia o loop da interface gráfica. O script fica travado aqui até o usuário fechar a janela.
    webview.start()
    
    # 4. Ao fechar a janela, encerramos também o servidor Streamlit e todos os seus filhos
    print("Encerrando o sistema...")
    
    if os.name == 'nt':
        # Envia sinal de CTRL_BREAK_EVENT para toda a árvore de processo no Windows
        streamlit_process.send_signal(subprocess.signal.CTRL_BREAK_EVENT)
    else:
        streamlit_process.terminate()
        
    try:
        streamlit_process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        streamlit_process.kill()

if __name__ == "__main__":
    main()
