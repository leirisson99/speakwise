# Plano — 000-fundacao-backend

Base: spec aprovada em 2026-12-15. Escopo: RF-01 a RF-07 (RF-01 e RF-06 já têm a carcaça pronta, ver `implementation.md`).

## Visão geral

```
api/app.py ──► api/routes/health.py
   │  └──────► api/error_handlers.py ──► domain/errors.py (SpeakwiseError)
   └─────────► infrastructure/config.py (Settings)

infrastructure/llm/model_factory.py ──► infrastructure/config.py
```

`api/main.py` só expõe `app = create_app()` para o `uvicorn`; os testes importam de `api/app.py`, assim importar o módulo não cria um app global com a configuração do ambiente.

## Classes e funções

| Item | Camada | Responsabilidade (uma razão para mudar) |
| --- | --- | --- |
| `SpeakwiseError(Exception)` | domain | Base de todos os erros de domínio. Guarda a mensagem para o usuário, em português. |
| `Settings(BaseSettings)` | infrastructure | Lê o `.env` e valida os tipos. Não contém regra de negócio. |
| `build_llm_model(settings) -> OpenAIModel` | infrastructure/llm | Monta o modelo do Strands apontando para o OpenRouter. Não chama a rede. |
| `create_app(settings) -> FastAPI` | api | Compõe o app: CORS, rotas e handlers. |
| `STATUS_POR_ERRO` + `tratar_erro_de_dominio` | api | Único lugar que traduz exceção de domínio em HTTP. |
| `health` (rota) | api | Devolve `{"status": "ok"}`. |

### Settings

Campos (nomes em inglês, variáveis do `.env.example`): `openrouter_api_key: SecretStr` (padrão vazio), `openrouter_base_url`, `openrouter_model`, `whisper_model`, `whisper_compute_type`, `database_url`, `audio_storage_dir: Path`, `frontend_origin`.

Decisões:
- O `.env` fica na **raiz do repositório** (onde está o `.env.example`). `Settings` o localiza pelo caminho do próprio arquivo, não pelo diretório atual, para funcionar com `uvicorn` rodando de `backend/`.
- Caminhos relativos do `.env.example` passam a ser relativos a `backend/` (`sqlite:///data/speakwise.db`, `data/audio`), porque é de lá que os comandos do CLAUDE.md rodam. Hoje o exemplo aponta para `backend/data/...`, o que ficaria `backend/backend/data` a partir de `backend/`.
- `SecretStr` evita vazar a chave em `repr` e logs.
- Variáveis desconhecidas no `.env` são ignoradas (`extra="ignore"`), para o arquivo poder crescer sem quebrar versões antigas.

### Erros e HTTP

`STATUS_POR_ERRO: dict[type[SpeakwiseError], int]` começa vazio; cada spec seguinte registra os seus (004 faz `NoSpeechDetected → 422` etc.). O handler procura o status pela hierarquia da exceção (`__mro__`); sem mapeamento, devolve 500. Corpo sempre `{"erro": "<mensagem>"}`.

### CORS

`CORSMiddleware` com `allow_origins=[settings.frontend_origin]`, métodos e cabeçalhos liberados, sem credenciais (não há cookie nem login na V1).

## Arquivos

Criados:
- `backend/src/speakwise/domain/errors.py`
- `backend/src/speakwise/infrastructure/config.py`
- `backend/src/speakwise/infrastructure/llm/model_factory.py`
- `backend/src/speakwise/api/app.py`, `api/main.py`, `api/error_handlers.py`, `api/routes/health.py`
- `backend/tests/integration/test_settings.py`, `backend/tests/integration/test_model_factory.py`
- `backend/tests/e2e/test_health.py`, `test_cors.py`, `test_error_handling.py`

Alterados:
- `.env.example` (caminhos relativos a `backend/`).
- `specs/000-fundacao-backend/implementation.md`.

## Dependências novas

Nenhuma: tudo já está no `pyproject.toml` (`fastapi`, `pydantic-settings`, `strands-agents[openai]`, `httpx` para o `TestClient`).

## Estratégia de testes

- `Settings` e `build_llm_model` ficam em `tests/integration/` porque são infraestrutura. Os testes de ambiente usam `monkeypatch.setenv` e `_env_file=None`; só um teste lê arquivo (o `.env.example` real).
- Teste que mantém `.env.example` e os padrões de `Settings` iguais (CA-02): carrega o exemplo como `_env_file` e compara com os padrões.
- `build_llm_model`: confere `base_url` e `model_id`; a ausência de rede é garantida por o `OpenAIModel` só abrir a conexão quando é chamado (verificado: construir com chave vazia não falha). Para provar, o teste troca `socket.socket.connect` por uma função que falha.
- E2E com `TestClient`: `/health`, CORS (origem permitida, outra origem e pré-voo) e uma rota de teste que lança uma subclasse de `SpeakwiseError`.
- CA-06 (hooks) é manual: rodar os scripts com entrada simulada e registrar o resultado.

## Riscos

| Risco | Mitigação |
| --- | --- |
| API do Strands muda entre versões | Fixar `strands-agents` no `uv.lock` e manter a fábrica num único arquivo. |
| `OpenAIModel` passar a validar a chave na construção | Teste CA-04 quebra de forma visível; a fábrica trata chave vazia sem abrir conexão. |
| `.env` lido do lugar errado | Caminho calculado a partir do arquivo, com teste do `.env.example`. |
| Módulo `main.py` criar app com ambiente sujo nos testes | Testes só importam `api/app.py`. |
