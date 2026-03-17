# Project Law (Gemini.md)

## North Star
- Dashboard web interativo para controle de despesas, exibindo o mês atual, histórico de até 6 meses e comparativo com o mês anterior.

## Source of Truth & Integrações
- Banco de dados local SQLite (`database/financas.db`).

## Delivery Payload
- Aplicativo Desktop Nativo (Streamlit encapsulado via PyWebView e compilado com PyInstaller).

## Estrutura de Dados das Despesas (A.N.T. Schema)
- Identificador Único
- Data e Hora da Transação (Data atual local por padrão. Hora é opcional).
- Valor
- Tipo de Transação (Opções: Receita, Despesa)
- Categoria Geral (Opções: Casa, Pessoal, Familiar)
- Categoria Específica (Luz, Água, Gasolina, etc + Personalizadas)
- Tipo de Pagamento (Cartão, Pix, Dinheiro)
- Descrição (Opcional)
- Extraordinário (Booleano: Sim/Não. Exclui transação de médias/tendências).
- Origem da Inserção (App ou Planilha)

## Regras de Comportamento Visual (Mês Atual vs. Mês Anterior)
- O cálculo de "média de gastos", comparativos e a "linha de tendência" devem excluir obrigatoriamente as transações marcadas como "Extraordinárias" para não distorcer o padrão de vida real do usuário.
- A "linha de tendência" no gráfico demonstrativo só deve ser renderizada se houver dados registrados de pelo menos 3 meses distintos no banco de dados. Caso contrário, exibir apenas a linha de evolução do mês atual.
- **Verde**: Gasto menor que o mês passado.
- **Azul**: Gasto estritamente igual ao mês passado.
- **Amarelo**: Gasto maior, com limite de até 5% de aumento.
- **Vermelho**: Gasto que ultrapassa 5% de aumento em relação ao mês anterior.

## Architectural Invariants
- Protocol: B.L.A.S.T.
- Architecture: A.N.T. 3-Layer
- Logic: Deterministic Python Scripts (Layer 3)

## Maintenance Log
- 2026-03-10: Initialized Project Structure.
- 2026-03-10: Defined Blueprint and Data Schema.
