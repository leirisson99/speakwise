# Tarefas — 000-fundacao-backend

Ordem de execução. Cada tarefa é um ciclo vermelho → verde → refatorar, registrado em `implementation.md`, e termina com commit pequeno (Conventional Commits).

- [x] **T1 — Settings com padrões do `.env.example`** (RF-02, CA-02)
  - Teste: `tests/integration/test_settings.py::test_padroes_batem_com_o_env_example` e `::test_chave_do_openrouter_vem_vazia_por_padrao`.
  - Código: `infrastructure/config.py`; ajustar caminhos do `.env.example`.
  - Commit: `feat: adiciona Settings com padrões do .env.example`
- [x] **T2 — Settings lê variáveis de ambiente** (RF-02, CA-02)
  - Teste: `::test_le_valores_das_variaveis_de_ambiente`, `::test_ignora_variaveis_desconhecidas`.
  - Commit: `feat: Settings lê variáveis de ambiente`
- [x] **T3 — Fábrica do modelo Strands para o OpenRouter** (RF-04, CA-04)
  - Teste: `tests/integration/test_model_factory.py::test_usa_base_url_e_modelo_das_settings`, `::test_construir_o_modelo_nao_abre_conexao`.
  - Código: `infrastructure/llm/model_factory.py`.
  - Commit: `feat: build_llm_model aponta o Strands para o OpenRouter`
- [x] **T4 — App FastAPI e `GET /health`** (RF-03, CA-03)
  - Teste: `tests/e2e/test_health.py::test_health_responde_ok`.
  - Código: `api/app.py`, `api/main.py`, `api/routes/health.py`.
  - Commit: `feat: create_app com GET /health`
- [x] **T5 — CORS para o frontend** (RF-07, CA-07)
  - Teste: `tests/e2e/test_cors.py::test_libera_a_origem_configurada`, `::test_nao_libera_outra_origem`, `::test_responde_ao_preflight`.
  - Commit: `feat: libera CORS para a origem do frontend`
- [x] **T6 — Tradução de erros de domínio para HTTP** (RF-05, CA-05)
  - Teste: `tests/e2e/test_error_handling.py::test_erro_de_dominio_vira_status_mapeado_com_corpo_erro` e, sem CA novo, `::test_erro_sem_mapeamento_vira_500`.
  - Código: `domain/errors.py`, `api/error_handlers.py`.
  - Commit: `feat: traduz SpeakwiseError em resposta HTTP`
- [x] **T7 — Verificar os hooks do harness** (RF-06, CA-06)
  - Verificação manual: `guard-files.sh` bloqueia `.env`; `format-python.sh` formata e reprova arquivo com erro de lint; `session-context.sh` lista as specs. Resultado em `implementation.md`.
  - Commit: `docs: registra verificação dos hooks`
- [x] **T8 — Fechamento**
  - `pytest --cov`, `ruff check`, `ruff format --check`, `mypy`; rodar o subagente `architecture-reviewer`; atualizar `CLAUDE.md` se algum comando mudou; preencher o portão 3 em `approval.md` e pedir a sua aprovação.
