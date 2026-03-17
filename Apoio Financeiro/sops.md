# Standard Operating Procedures (SOPs) - Layer 3

Este documento define as regras lógicas determinísticas (SOPs) para a interação com o banco de dados (SQLite), seguindo o protocolo B.L.A.S.T. e a arquitetura A.N.T. de 3 camadas.

## SOP: Expense Insertion Logic

**Objetivo:** Garantir a consistência e a validade dos dados inseridos no banco (tabela `despesas`).

**Regras de Negócio:**
1.  **Formatos Suportados:**
    -   `id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
    -   `data_hora`: `TEXT` no formato ISO 8601 (`YYYY-MM-DD HH:MM:SS`). Captura automática pelo horário local na criação do registro, permitindo edição manual.
    -   `valor`: `REAL` obrigatório (positivo) com duas casas decimais.
    -   `categoria`: `TEXT` obrigatório (Dropdown no frontend).
    -   `descricao`: `TEXT` opcional.
    -   `origem`: `TEXT` obrigatório (App ou Planilha). Padrão para novas inserções será "App".
2.  **Validação de Integridade:** Antes da inserção (`INSERT`), o sistema deve verificar se `valor` > 0 e se os campos obrigatórios não são nulos.
3.  **Manejo de Transações:** Toda a operação de inserção deve ser envolvida num bloco `try...except`, com commit em caso de sucesso e retorno apropriado do ID gerado, ou rollback automático pelo sqlite em caso de exceção.

## SOP: Data Retrieval Logic

**Objetivo:** Padronizar as consultas (`SELECT`) para alimentar os DataFrames no frontend, garantindo que o Web App possua exatamente os recortes de tempo necessários para o Dashboard.

**Regras de Negócio:**
1.  **Consulta Geral (Read All):**
    -   Deve retornar todas as despesas ordenadas da mais recente (descendente por `data_hora`) para a mais antiga.
2.  **Consulta Mensal (Mês Atual vs. Mês Anterior):**
    -   Para o dashboard, o banco deve permitir o filtro dinâmico através de `data_hora` via cláusulas `LIKE 'YYYY-MM%'` ou funções temporais, para retornar a soma total consumida em um dado mês/ano.
3.  **Consulta do Histórico de 6 Meses:**
    -   O sistema precisará extrair as despesas agrupadas por mês dos últimos 6 meses a partir da data atual da consulta, a fim de gerar o gráfico evolutivo.
4.  **Estrutura de Retorno:**
    -   Todas as consultas via script local (`db_manager.py`) devem de preferência retornar DataFrames do `pandas` ou uma lista de dicionários nativos, isolando o frontend de acessar o cursor SQL diretamente (preservando o formato A.N.T. 3-Layer).
