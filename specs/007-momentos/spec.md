# 007 — Momentos

## Contexto

Cruzar fala e corpo por segundo para achar os pontos em que os dois mostram insegurança juntos. Domínio puro, sobre `SecondSample` (spec 004) e as métricas de fala (spec 001).

## Requisitos

- **RF-01** `BodyMetrics` (value object): médias de contato visual, cabeça baixa, mãos visíveis, gestos, postura e sorriso, todas de 0 a 1.
- **RF-02** `BodySummarizer.resumir(amostras) -> BodyMetrics`; lista vazia devolve `None`.
- **RF-03** `BodyConfig`: limites de insegurança corporal (contato visual abaixo de 0,4; cabeça baixa acima de 0,6; padrões ajustáveis).
- **RF-04** Sinais de fala por segundo: palavra viciosa, palavra pouco clara ou pausa longa que cobre o segundo.
- **RF-05** `MomentDetector.detectar(metricas_fala, amostras) -> list[Moment]`: segundo é candidato quando há ao menos um sinal de fala **e** ao menos um sinal corporal; segundos consecutivos viram um único `Moment`.
- **RF-06** `Moment` (imutável): `inicio_s`, `fim_s`, `sinais_fala`, `sinais_corpo`; valida `fim >= inicio`.
- **RF-07** Sem amostras corporais, `detectar` devolve lista vazia.

## Critérios de aceite

- **CA-01** Dadas amostras com contato visual 0,8 em todos os segundos, então `BodyMetrics.contato_visual == 0,8`.
- **CA-02** Dado vício falado no segundo 5 e contato visual 0,2 no segundo 5, então há um momento em 5.
- **CA-03** Dado vício no segundo 5 e corpo confiante, então não há momento.
- **CA-04** Dado sinal corporal ruim sem sinal de fala, então não há momento.
- **CA-05** Dados insegurança nos segundos 5, 6 e 7, então um único `Moment` de 5 a 7.
- **CA-06** Dados segundos 5 e 8, então dois momentos separados.
- **CA-07** Dada pausa longa de 3 a 5 s e cabeça baixa em 4, então o momento cobre 4.
- **CA-08** Dada lista vazia de amostras, então `BodySummarizer` devolve `None` e `MomentDetector` devolve lista vazia.
- **CA-09** Dados limites de `BodyConfig` alterados, então a detecção muda de acordo.

## Questões em aberto

1. Os limites 0,4 (contato visual) e 0,6 (cabeça baixa) são só ponto de partida; use o primeiro take real para calibrar.
2. Os segundos de fala são calculados pelo `floor` do início da palavra; uma palavra que cruza dois segundos conta no segundo em que começa. Aceita?
3. A integração em `AnalyzeTake` e na resposta da API entra nesta spec (extensão de 004).

## Fora de escopo

Cálculo das proporções a partir de landmarks (spec 006, frontend).
