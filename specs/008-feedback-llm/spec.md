# 008 — Feedback do LLM

## Contexto

Gerar 2 ou 3 pontos de treino para o dia seguinte a partir das métricas da sessão. Usa OpenRouter como provedor e Strands Agents para orquestrar o agente, atrás da porta `FeedbackGenerator`. Uma falha do LLM nunca derruba o treino.

## Requisitos

- **RF-01** Porta `FeedbackGenerator` (`Protocol`): `gerar(entrada: FeedbackInput) -> Feedback`.
- **RF-02** `FeedbackInput` (DTO): métricas de fala, clareza e trocas, métricas corporais e momentos. **Não inclui áudio nem vídeo.**
- **RF-03** `Feedback` (value object): 2 ou 3 `pontos`, cada um com `titulo` e `exercicio` curto. Valida a quantidade.
- **RF-04** `StrandsFeedbackGenerator`: `Agent` do Strands com `OpenAIModel` apontando para o OpenRouter (`build_llm_model` da spec 000), saída estruturada, prompt de sistema em português do Brasil, tom direto e sem elogio vazio.
- **RF-05** Na borda do LLM, qualquer falha (rede, chave ausente, saída inválida, timeout) é capturada, registrada com `logging` e vira "sem feedback". É o único `except Exception` permitido do projeto.
- **RF-06** `AnalyzeTake` chama o gerador depois de persistir as métricas; a sessão guarda o feedback ou `None`.
- **RF-07** `FakeFeedbackGenerator` escrito à mão para os testes.
- **RF-08** Tempo limite configurável (padrão 30 s).

## Critérios de aceite

- **CA-01** Dado `FakeFeedbackGenerator`, quando `AnalyzeTake` roda, então a sessão salva tem o feedback.
- **CA-02** Dado gerador que lança erro, então a sessão é salva, a resposta é 201 e `feedback` é `null`.
- **CA-03** Dado `Feedback` com 1 ou 4 pontos, então o construtor lança erro.
- **CA-04** Dado o adaptador com modelo falso do Strands, quando a saída é válida, então devolve `Feedback` com 2 ou 3 pontos (integração, sem rede).
- **CA-05** Dado saída inválida do modelo, então o adaptador devolve "sem feedback" e registra o erro.
- **CA-06** Dado `OPENROUTER_API_KEY` vazia, então o app sobe e as sessões saem sem feedback.
- **CA-07** O `FeedbackInput` não carrega caminho nem bytes de áudio (teste de estrutura).
- **CA-08** Chamada real ao OpenRouter fica num teste com marcador `live`, fora do `pytest` padrão.

## Decisões propostas

- A transcrição em texto vai ao OpenRouter junto com as métricas, porque o feedback precisa dela. O áudio e o vídeo nunca saem.
- Modelo vem de `OPENROUTER_MODEL`.

## Questões em aberto

1. Aceita enviar a transcrição ao provedor? Se não, o feedback usa só números e perde qualidade.
2. Strands é carregado no módulo `infrastructure/llm` apenas, sem vazar para domínio ou aplicação. Confirma?
3. Como `structured_output` varia entre versões do Strands, o `plan.md` fixa a versão e o método.

## Fora de escopo

Feedback comparando sessões (histórico), conversa com o agente, múltiplos agentes.
