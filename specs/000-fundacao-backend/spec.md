# 000 — Fundação do backend

## Contexto

Antes das specs de domínio (001 em diante), o backend precisa de uma base executável: estrutura de camadas, configuração por ambiente, aplicação FastAPI mínima e a composição do provedor de IA (OpenRouter via Strands). Sem isso, cada spec reinventa a infraestrutura.

## Requisitos

- **RF-01** Estrutura de camadas `domain / application / infrastructure / api` com a regra de dependência verificada por teste automatizado.
- **RF-02** `Settings` (pydantic-settings) lê o `.env`: chave, URL base e modelo do OpenRouter; modelo e tipo de computação do Whisper; URL do banco; pasta de áudio. Falta de `OPENROUTER_API_KEY` não impede o app de subir (o LLM é opcional no treino).
- **RF-03** Fábrica de aplicação FastAPI (`create_app`) com `GET /health` retornando `{"status": "ok"}`.
- **RF-04** Fábrica de modelo Strands (`build_llm_model(settings)`) que devolve um `OpenAIModel` apontando para o OpenRouter, sem chamar a rede na construção.
- **RF-05** Mapeamento de erros de domínio para HTTP concentrado na camada `api` (um handler por exceção base `SpeakwiseError`).
- **RF-07** CORS liberado para a origem do frontend (`FRONTEND_ORIGIN`, padrão `http://localhost:3000`), exigido pela spec 010.
- **RF-06** Harness do agente de código: `.claude/settings.json`, hooks (formatar/lint Python, proteger `.env`, estado das specs), skill `new-spec` e subagente `architecture-reviewer`.

## Critérios de aceite

- **CA-01** (RF-01) Dado o código-fonte, quando o teste de arquitetura roda, então nenhuma camada importa de camada externa a ela.
- **CA-02** (RF-02) Dado um `.env` com as variáveis, quando `Settings` é criado, então os campos refletem os valores; dado nenhum `.env`, então os padrões do `.env.example` se aplicam e a chave fica vazia.
- **CA-03** (RF-03) Dado o app criado, quando `GET /health`, então 200 e `{"status": "ok"}`.
- **CA-04** (RF-04) Dadas as settings, quando `build_llm_model` roda, então o modelo usa `base_url` e `model_id` das settings e nenhuma requisição é feita.
- **CA-05** (RF-05) Dado um caso de uso que lança uma subclasse de `SpeakwiseError`, quando a rota é chamada, então a resposta tem o status mapeado e um corpo `{"erro": "<mensagem>"}`.
- **CA-07** (RF-07) Dada a origem configurada, quando o navegador faz uma requisição com cabeçalho `Origin` igual a ela, então a resposta traz `access-control-allow-origin` com essa origem; com outra origem, não traz.
- **CA-06** (RF-06) Os hooks bloqueiam escrita em `.env` e rodam ruff após editar `.py` (verificação manual registrada em `implementation.md`).

## Decisões já tomadas

- Provedor de IA: **OpenRouter**, via API compatível com OpenAI.
- Orquestração de agentes: **Strands Agents** (`strands-agents[openai]`), atrás da porta `FeedbackGenerator`. O domínio e a aplicação não conhecem Strands.
- Gestão de pacotes: **uv**, Python 3.12 (Strands e faster-whisper ainda não cobrem 3.14).

## Fora de escopo

Qualquer regra de fala/corpo (specs 001+), transcrição real, persistência, frontend.
