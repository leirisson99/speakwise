# Implementação — 000-fundacao-backend

## Desvio registrado (antes do portão 1)

A pedido do usuário ("construir a carcaça do backend"), foram criados **antes da aprovação** itens de configuração sem regra de negócio:

- `backend/pyproject.toml` (dependências, ruff, mypy strict, pytest) e `uv sync` com Python 3.12.
- Pacotes vazios das camadas com `__init__.py` e pastas `tests/{unit,integration,e2e,fixtures}`.
- `tests/unit/test_architecture.py` (guarda da regra de dependência, cobre RF-01/CA-01; já passa porque as camadas estão vazias).
- Harness: `.claude/settings.json`, hooks, skill `new-spec`, subagente `architecture-reviewer`, `.gitignore`, `.env.example`.

Nenhum código de produção (Settings, app, rotas, fábrica Strands) foi escrito. Isso só começa após os portões 1 e 2.

Verificado: `pytest` 4 passando, `ruff check`, `ruff format --check` e `mypy --strict` limpos.

## T1 — Settings com padrões do `.env.example` (2026-12-15)

- Teste: `tests/integration/test_settings.py` (`test_chave_do_openrouter_vem_vazia_por_padrao`, `test_padroes_batem_com_o_env_example`).
- Vermelho: `ModuleNotFoundError: speakwise.infrastructure.config`.
- Verde: `infrastructure/config.py` com `Settings`; `.env.example` passou a usar caminhos relativos a `backend/` (como no plano).
- Refatoração: nenhuma necessária.

## T2 — Settings lê variáveis de ambiente (2026-12-15)

- Testes: `test_le_valores_das_variaveis_de_ambiente`, `test_ignora_variaveis_desconhecidas_do_env`, `test_nao_expoe_a_chave_na_representacao`.
- **Sem vermelho:** os três passaram de primeira, porque a configuração da T1 (`BaseSettings`, `extra="ignore"`, `SecretStr`) já entrega o comportamento. São testes de caracterização que travam o contrato; não houve código novo.

## T3 — Fábrica do modelo Strands (2026-12-15)

- Testes: `tests/integration/test_model_factory.py` (`test_usa_base_url_e_modelo_das_settings`, `test_construir_o_modelo_nao_abre_conexao`).
- Vermelho: `ModuleNotFoundError: speakwise.infrastructure.llm.model_factory`.
- Verde: `build_llm_model` com `OpenAIModel(client_args=..., model_id=...)`; o teste de rede troca `socket.socket.connect` por uma função que falha.
- Refatoração: nenhuma.

## T4 — App FastAPI e `GET /health` (2026-12-15)

- Teste: `tests/e2e/test_health.py::test_health_responde_ok` (fixtures `settings` e `client` em `tests/e2e/conftest.py`).
- Vermelho: `ModuleNotFoundError: speakwise.api.app` (o erro apareceu no `conftest`).
- Verde: `api/app.py` (`create_app`), `api/main.py` (`app = create_app(Settings())`), `api/routes/health.py`.

## T5 — CORS (2026-12-15)

- Testes: `tests/e2e/test_cors.py` (origem configurada, outra origem, pré-voo).
- Vermelho: 2 falhas (`KeyError: access-control-allow-origin` e pré-voo); o teste da outra origem já passava, por ser a ausência do cabeçalho.
- Verde: `CORSMiddleware` com `allow_origins=[settings.frontend_origin]`, sem credenciais.

## T6 — Erros de domínio em HTTP (2026-12-15)

- Testes: `tests/e2e/test_error_handling.py` (status mapeado com corpo `{"erro": ...}`, subclasse herda o status do pai, erro sem mapeamento vira 500).
- Vermelho: `ModuleNotFoundError: speakwise.api.error_handlers`.
- Verde: `domain/errors.py` (`SpeakwiseError`), `api/error_handlers.py` (`STATUS_POR_ERRO`, busca pelo `__mro__`), handler registrado em `create_app`.
- Refatoração: exceções de teste renomeadas para `FakeDomainError`/`FakeSpecificError` (regra N818 do ruff); removido `type: ignore` desnecessário. Testes continuaram verdes.
- Teste extra além da tabela do plano: `test_subclasse_herda_o_status_do_erro_pai`.

## T7 — Verificação dos hooks (2026-12-15, CA-06)

- `guard-files.sh`: bloqueia `.env`, `.venv/`, `uv.lock` (exit 2); libera `backend/src/a.py` (exit 0).
- `format-python.sh`: arquivo `x   =  1` + `print(x)` em `backend/src/` foi formatado e reprovado com exit 2 e a mensagem do ruff (T201). Um `import os` não usado voltou exit 0 porque o `ruff --fix` o remove sozinho, o que é o esperado. Arquivo fora de `backend/` é ignorado.
- `session-context.sh`: lista as 12 specs com o status dos três portões.
- O arquivo temporário usado no teste foi apagado.

## T8 — Fechamento (2026-12-15)

- `pytest`: todos passando; `ruff check`, `ruff format --check` e `mypy --strict` limpos.
- Cobertura: 100% em `domain/` (`application/` ainda vazia) e no pacote todo após estreitar o tipo no handler de erros (`assert isinstance`, em vez de um ramo `raise` inalcançável).
- Checagem de dependências por grep: `domain` não importa nada do projeto; `api` importa de `domain` e `infrastructure`; sem `print` nem `except Exception`.
- **Desvio do plano:** adicionado `tests/e2e/test_entrypoint.py` (não previsto), porque `api/main.py` ficava sem cobertura e é o ponto de entrada do `uvicorn`. Os demais testes continuam importando `api/app.py`.
- **Não executado:** o subagente `architecture-reviewer`; a checagem acima foi feita à mão por grep.
