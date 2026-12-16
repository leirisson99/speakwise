# 011 — Histórico no frontend

## Contexto

Tela `/historico` com a evolução do usuário ao longo das sessões, usando `GET /sessions` (spec 009) e reaproveitando `ResultadoDoTake` (005) para ver uma sessão.

## Requisitos

- **RF-01** Rota `/historico` carrega `GET /sessions` pelo cliente da 010, com estados de carregamento, vazio e erro.
- **RF-02** Funções puras em `lib/` transformam `SessionSummary[]` em séries cronológicas por métrica: ritmo, vícios, clareza e contato visual. Valores `null` viram buracos na série, não zeros.
- **RF-03** Um gráfico de linha por métrica em `features/history/`, com eixo no tempo e rótulo legível; componentes de apresentação sem lógica.
- **RF-04** Filtro por texto de treino (usa `GET /textos`) e por período; ao mudar, recarrega com os filtros da 009.
- **RF-05** Paginação "carregar mais" usando `limite` e `deslocamento`.
- **RF-06** Clicar num ponto ou linha abre `/historico/[id]`, que busca `GET /sessions/{id}` e mostra `ResultadoDoTake`.
- **RF-07** Cartão de resumo com a média das últimas 5 sessões e a variação em relação às 5 anteriores, calculada por função pura.
- **RF-08** Faixa de referência no gráfico de ritmo, vinda da faixa configurada (130 a 170 ppm, spec 001), exposta pelo backend ou definida numa constante do frontend alinhada à spec.

## Critérios de aceite

- **CA-01** Dadas 3 sessões fora de ordem, quando a série é montada, então os pontos saem em ordem cronológica crescente.
- **CA-02** Dada sessão com `clareza == null`, então a série de clareza tem lacuna naquele ponto.
- **CA-03** Dadas 10 sessões, então o resumo compara a média das 5 mais recentes com a das 5 anteriores; com menos de 6, não mostra variação.
- **CA-04** Dada lista vazia, então a tela mostra o estado vazio com link para `/`.
- **CA-05** Dada falha de rede, então a tela mostra o erro e "Tentar de novo".
- **CA-06** Dado filtro por `texto_id`, então a requisição leva esse parâmetro e a lista é substituída.
- **CA-07** Dado `total` maior que os itens carregados, então "Carregar mais" aparece e anexa a próxima página; quando completo, some.
- **CA-08** Dado `/historico/[id]` com id inexistente (404), então mostra "Sessão não encontrada" com volta ao histórico.
- **CA-09** Dado `ResultadoDoTake` reutilizado, então mostra a mesma saída da tela de treino para a mesma sessão.

## Questões em aberto

1. Biblioteca de gráficos: proponho Recharts (justificada no plano). Prefere gráficos feitos em SVG próprio para não adicionar dependência?
2. Eixo X por data ou por índice da sessão? Proponho data.

## Fora de escopo

Exclusão ou edição de sessões, exportação, comparação lado a lado de duas sessões.
