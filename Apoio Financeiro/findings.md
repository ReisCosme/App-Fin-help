# Project Findings

## Technology Stack
- **Database**: SQLite (Local offline storage for enhanced speed and privacy)
- **Frontend**: Streamlit (Requested for ease of execution)
- **Language**: Python (Deterministic tools)

## Logic Constraints
- Color coding based on monthly comparison:
    - < 0% diff: Green
    - = 0% diff: Blue
    - 0% < diff <= 5%: Yellow
    - > 5% diff: Red
- Expense Data Structure: ID, Timestamp, Value, Category, Description, Source.

## Integração SQLite (Fase 1 - Pivot)
- **Mudança Estratégica**: Abandono da API do Google Sheets em favor do armazenamento local offline (SQLite).
- **Motivação**: Maior velocidade de acesso, dispensa necessidade de internet, e aumento da privacidade dos dados financeiros locais.
- **Ferramental**: Utilização da biblioteca nativa `sqlite3` do Python. Nenhuma dependência extra de conexão é necessária.
