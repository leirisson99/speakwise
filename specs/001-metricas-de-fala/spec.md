# 001 — Métricas de fala

## Contexto

Dada uma transcrição com tempo por palavra, calcular ritmo, vícios de linguagem, pausas longas e palavras pouco claras. É domínio puro: não conhece Whisper, disco nem rede. Define também o value object `Word`, base das specs seguintes.

## Requisitos

- **RF-01** `Word` (value object imutável): `texto`, `inicio_s`, `fim_s`, `confianca` (0 a 1). Valida `fim >= inicio` e confiança no intervalo.
- **RF-02** `SpeechConfig` (objeto de configuração do domínio): lista de vícios, pausa longa (padrão 0,8 s), confiança mínima (padrão 0,5), faixa de ritmo adequado.
- **RF-03** `SpeechAnalyzer.analisar(palavras) -> SpeechMetrics` com:
  - **ritmo**: palavras por minuto, do início da primeira palavra ao fim da última;
  - **vícios**: contagem total e por vício, comparando em minúsculas e sem pontuação;
  - **pausas longas**: lista de `(inicio_s, fim_s)` onde o intervalo entre palavras consecutivas ≥ pausa longa;
  - **palavras pouco claras**: palavras com confiança < mínima, com o tempo de cada uma.
- **RF-04** `SpeechMetrics` é imutável, valida seus campos e expõe os nomes em português (`vicios`, `pausas_longas`, `palavras_pouco_claras`, `ritmo_ppm`).

## Critérios de aceite

- **CA-01** Dado 120 palavras faladas em exatamente 60 s, quando analisado, então `ritmo_ppm == 120`.
- **CA-02** Dado texto com "né" e "tipo", quando analisado, então ambos são contados como vício, com contagem por termo.
- **CA-03** Dado "Né?" com maiúscula e pontuação, então conta como o vício "né".
- **CA-04** Dado intervalo de 0,8 s entre duas palavras, então é pausa longa; com 0,79 s, não é.
- **CA-05** Dado palavra com confiança 0,49, então é pouco clara; com 0,5, não é.
- **CA-06** Dada lista vazia de palavras, então `SpeechAnalyzer` devolve métricas zeradas, sem dividir por zero.
- **CA-07** Dado `Word` com `fim < inicio` ou confiança fora de 0 a 1, então o construtor lança erro de domínio.
- **CA-08** Dada uma `SpeechConfig` com outra lista de vícios, então só esses são contados.

## Decisões propostas

- Lista inicial de vícios (uma palavra cada): `né`, `tipo`, `então`, `assim`, `hum`, `ah`, `éh`, `sabe`, `entendeu`, `basicamente`.
- Faixa de ritmo adequado: 130 a 170 ppm. Fica na `SpeechConfig`; a métrica só informa o número e se está dentro, fora ou abaixo.
- Vício é contado por palavra isolada, sem expressões de várias palavras.

## Questões em aberto

1. A faixa 130 a 170 ppm e a lista de vícios servem para você? Ajuste agora para não mexer depois (regra 6 do CLAUDE.md).
2. "então" e "assim" muitas vezes são uso legítimo. Aceita contar todo uso como vício na V1?

## Fora de escopo

Comparação com texto de referência (002), transcrição (003), expressões de várias palavras como "na verdade".
