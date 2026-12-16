# Tarefas — 004-analisar-take

Pré-requisitos: 003 concluída (portão 3). Cada tarefa é um ciclo vermelho → verde → refatorar e termina em commit. Ports e fakes nascem na tarefa que primeiro precisa deles.

**Domínio**
- [x] **T1 — `SecondSample`** (RF-01, CA-07 no domínio)
  - Testes: `test_second_sample.py::test_rejeita_proporcao_fora_de_0_a_1` (por campo), `::test_rejeita_segundo_negativo`, `::test_e_imutavel`.
  - Commit: `feat: value object SecondSample`
- [x] **T2 — `TakeLimits` e `PracticeSession`** (RF-02, RF-11)
  - Testes: `test_take_limits.py::test_padrao_e_300_segundos`, `::test_rejeita_limite_nao_positivo`; `test_practice_session.py::test_rejeita_duracao_negativa`, `::test_e_imutavel`.
  - Commit: `feat: PracticeSession e TakeLimits`

**Aplicação**
- [x] **T3 — `AnalyzeTake` com referência** (RF-03, CA-01)
  - Teste: `test_analyze_take.py::test_sessao_salva_tem_metricas_de_fala_e_clareza`. Cria portas, DTO, fakes e o erro `PracticeTextNotFound`.
  - Commit: `feat: caso de uso AnalyzeTake`
- [x] **T4 — Sem texto de referência** (CA-02)
  - Teste: `::test_sem_texto_a_sessao_nao_tem_comparacao`.
  - Commit: `test: AnalyzeTake sem texto de referência`
- [x] **T5 — Texto inexistente** (CA-03)
  - Testes: `::test_texto_inexistente_lanca_erro`, `::test_texto_inexistente_nao_salva_audio_nem_sessao`.
  - Commit: `feat: AnalyzeTake valida o texto antes de salvar`
- [x] **T6 — Falha de transcrição** (CA-04)
  - Testes: `::test_sem_fala_nao_persiste_a_sessao_e_remove_o_audio`, `::test_audio_invalido_remove_o_audio`.
  - Commit: `feat: AnalyzeTake desfaz o áudio quando a transcrição falha`
- [x] **T7 — Take longo demais** (RF-11, CA-11)
  - Testes: `::test_take_acima_do_limite_lanca_erro_e_remove_o_audio`, `::test_take_exatamente_no_limite_e_aceito`.
  - Commit: `feat: limita a duração do take`
- [x] **T8 — `GetSession` e `ListPracticeTexts`** (RF-04, CA-09, CA-10 na aplicação)
  - Testes: `test_get_session.py::test_devolve_a_sessao_salva`, `::test_inexistente_lanca_session_not_found`; `test_list_practice_texts.py::test_lista_os_textos_do_catalogo`.
  - Commit: `feat: casos de uso GetSession e ListPracticeTexts`

**Infraestrutura**
- [x] **T9 — Repositório SQLite** (RF-05, CA-05)
  - Testes: `test_sqlite_session_repository.py::test_ida_e_volta_com_comparacao_e_corpo`, `::test_ida_e_volta_sem_comparacao_nem_corpo`, `::test_buscar_inexistente_devolve_none`, `::test_cria_a_tabela_ao_construir`. Inclui `Settings.sqlite_path`.
  - Commit: `feat: SqliteSessionRepository`
- [x] **T10 — Armazenamento de áudio** (RF-06)
  - Testes: `test_local_audio_storage.py::test_grava_com_nome_gerado_pelo_sistema`, `::test_sanitiza_a_extensao`, `::test_remover_apaga_o_arquivo`, `::test_remover_ignora_caminho_fora_da_pasta`.
  - Commit: `feat: LocalAudioStorage`
- [x] **T11 — Catálogo de textos** (RF-07, CA-10)
  - Testes: `test_json_text_catalog.py::test_lista_os_textos_do_arquivo`, `::test_busca_por_id`, `::test_busca_inexistente_devolve_none`, `::test_textos_versionados_sao_validos`. Cria `backend/textos/textos.json`.
  - Commit: `feat: JsonTextCatalog com textos iniciais`
- [x] **T12 — Relógio e gerador de ids**
  - Testes: `test_system_adapters.py::test_relogio_devolve_hora_utc_com_fuso`, `::test_ids_sao_unicos_e_em_formato_uuid`.
  - Commit: `feat: SystemClock e UuidIdGenerator`

**API**
- [x] **T13 — Contêiner e `GET /textos`** (RF-08, CA-10)
  - Testes: `test_texts_api.py::test_lista_os_textos_do_catalogo`, `::test_health_nao_cria_o_conteiner_real`. Inclui `Container`, `build_container`, `create_app(settings, container=None)`, `Settings.texts_file`.
  - Commit: `feat: GET /textos e contêiner de dependências`
- [x] **T14 — `POST /sessions`** (RF-08, CA-06)
  - Teste: `test_sessions_api.py::test_envio_valido_devolve_201_com_metricas`.
  - Commit: `feat: POST /sessions`
- [x] **T15 — Amostras corporais** (CA-07)
  - Testes: `::test_corpo_valido_e_guardado_na_sessao`, `::test_proporcao_fora_de_0_a_1_devolve_422`, `::test_json_malformado_devolve_422`, `::test_campos_extras_do_corpo_sao_ignorados`.
  - Commit: `feat: POST /sessions aceita as amostras corporais`
- [x] **T16 — Só áudio** (RF-10, CA-08)
  - Testes: `::test_arquivo_de_video_devolve_415`, `::test_tipo_audio_webm_com_codec_e_aceito`.
  - Commit: `feat: rejeita uploads que não são áudio`
- [x] **T17 — Tamanho máximo do upload** (RF-12, CA-12)
  - Testes: `::test_upload_acima_do_limite_devolve_413_e_nao_grava`, `::test_upload_no_limite_e_aceito`. Inclui `Settings.max_audio_mb`, `max_take_seconds`.
  - Commit: `feat: limita o tamanho do áudio enviado`
- [x] **T18 — `GET /sessions/{id}`** (RF-08, CA-09)
  - Testes: `::test_devolve_a_sessao_salva`, `::test_inexistente_devolve_404_com_erro`.
  - Commit: `feat: GET /sessions/{id}`
- [x] **T19 — Mapeamento de erros** (RF-09)
  - Testes: um por erro (`NoSpeechDetected` 422, `InvalidAudio` 415, `PracticeTextNotFound` 404, `TakeTooLong` 422, `InvalidValue` 422) e `::test_parte_obrigatoria_ausente_devolve_422_com_erro` (sem CA novo).
  - Commit: `feat: traduz erros de domínio da análise em HTTP`
- [x] **T20 — Fluxo completo** (CA-05 e CA-06 integrados)
  - Teste: `test_sessions_flow.py::test_post_e_get_usam_sqlite_e_audio_reais` (tmp_path, `FakeTranscriber`).
  - Commit: `test: fluxo completo de análise de take`

**Fechamento**
- [ ] **T21 — Fechamento**
  - `pytest`, `ruff`, `mypy`, cobertura (domain e application ≥ 90%), `CLAUDE.md` (árvore: `catalog/`, `clock.py`, `ids.py`, `audio_upload.py`, portas `Clock` e `IdGenerator`), `.env.example` (`TEXTS_FILE`, `MAX_AUDIO_MB`, `MAX_TAKE_SECONDS`), checagem de camadas, portão 3.
