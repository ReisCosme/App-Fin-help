# Instruções de Compilação (Build Desktop)

O projeto B.L.A.S.T. evoluiu o seu "Delivery Payload" para um **Aplicativo Desktop Nativo** na Fase 5.
Para compilar todo o servidor Streamlit (`app.py`), o banco de dados (`db_manager.py`) e o encapsulador de interface (`desktop_launcher.py`) num único arquivo executável para Windows (`.exe`), siga os passos abaixo no seu terminal.

## 1. Pré-Requisitos Pessoais
Certifique-se de instalar as ferramentas de compilação globais essenciais:
```bash
pip install pywebview pyinstaller
```

## 2. Comando de Compilação PyInstaller
No seu terminal (`powershell`), a partir da raiz do projeto (`c:\Users\reisa\.gemini\Apoio Financeiro`), rode exatamente o seguinte comando:

```bash
pyinstaller --name "BLAST_Financeiro" --onefile --windowed --add-data "app.py;." --add-data "tools;tools" --add-data "database;database" tools\desktop_launcher.py
```

### O que este comando faz?
- `--name "BLAST_Financeiro"`: Dá um nome oficial ao arquivo final (ex: `BLAST_Financeiro.exe`).
- `--onefile`: Encapsula todos os scripts, libs e o Python inteiro dentro de um `.exe` só (altamente portátil).
- `--windowed`: **Crucial.** Esconde a tela preta do console (terminal) do Windows rodando no fundo. O usuário só verá a janela bonita do App.
- `--add-data`: Garante que os arquivos e pastas secundárias listados (`app.py`, as `tools\`, etc) viajem embutidos e não sejam "esquecidos" no pacote final.

### Opcional: Adicionando um Ícone Personalizado
Se você tiver um arquivo `.ico` bonito salvo (exemplo: `icone_app.ico` na pasta raiz do projeto), você injeta dessa forma:

```bash
pyinstaller --name "BLAST_Financeiro" --onefile --windowed --icon=icone_app.ico --add-data "app.py;." --add-data "tools;tools" tools\desktop_launcher.py
```

## 3. Onde está o App pronto?
Assim que o processo (que costuma demorar 1 a 2 minutos) der `completed successfully`, o seu aplicativo estará silenciosamente aguardando dentro da nova pasta gerada chamada `dist\`.

Você pode abrir a pasta `dist\` e clicar duas vezes em `BLAST_Financeiro.exe`. A janela nativa abrirá processando seu Streamlit offline!
