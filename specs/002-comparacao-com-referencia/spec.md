# 002 — Comparação com a referência

## Contexto

Quando o treino usa um texto de referência (leitura no teleprompter), medir a clareza comparando o que foi transcrito com o texto lido: WER, trocas, omissões e inserções. Domínio puro; `jiwer` é a única biblioteca e entra pelo serviço, não pelo modelo.

## Requisitos

- **RF-01** `PracticeText` (entidade): `id`, `titulo`, `conteudo`.
- **RF-02** `ReferenceComparator.comparar(referencia, palavras) -> ReferenceComparison` com `wer`, `clareza`, `trocas`, `omissoes`, `insercoes`.
- **RF-03** Normalização antes de comparar: minúsculas, sem pontuação, espaços colapsados. Acentos são mantidos.
- **RF-04** `clareza = 1 - wer`, limitada ao intervalo 0 a 1.
- **RF-05** Cada troca informa `esperada` e `falada`; cada omissão informa `esperada`; cada inserção informa `falada`; todas com a posição na referência.
- **RF-06** `ReferenceComparison` é imutável e valida `wer >= 0` e `clareza` entre 0 e 1.

## Critérios de aceite

- **CA-01** Dado transcrição idêntica à referência, então `wer == 0` e `clareza == 1`.
- **CA-02** Dada uma palavra trocada em 10, então `wer == 0,1` e a troca lista esperada e falada.
- **CA-03** Dada uma palavra faltando, então ela aparece em `omissoes` e não em `trocas`.
- **CA-04** Dada uma palavra a mais, então aparece em `insercoes`.
- **CA-05** Dada diferença só de maiúsculas e pontuação, então `wer == 0`.
- **CA-06** Dado `wer > 1` (muitas inserções), então `clareza == 0`.
- **CA-07** Dada referência vazia, então lança `ReferenciaVazia`.

## Decisões propostas

- Acento diferente conta como troca ("e" ≠ "é"), porque o Whisper costuma acertar e a diferença é informativa.
- Números por extenso x algarismos não são normalizados na V1.

## Questões em aberto

1. Aceita manter acentos e não normalizar números na V1?

## Fora de escopo

Texto livre (sem referência): nesse caso a clareza fica ausente e só valem as métricas da 001.
