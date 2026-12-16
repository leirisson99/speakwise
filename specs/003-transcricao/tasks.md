# Tarefas — 003-transcricao

Pré-requisitos: 000, 001 e 002 concluídas. Cada tarefa é um ciclo vermelho → verde → refatorar e termina em commit.

- [x] **T1 — Porta `Transcriber` e `FakeTranscriber`** (RF-01, RF-02, CA-01)
  - Testes: `tests/unit/application/test_fake_transcriber.py::test_devolve_as_palavras_configuradas`, `::test_lanca_o_erro_configurado`, `::test_transcricao_rejeita_duracao_negativa`.
  - Código: `application/ports/transcriber.py`, `tests/fakes.py`.
  - Commit: `feat: porta Transcriber e FakeTranscriber`
- [x] **T2 — Fixar o PyAV e decodificar áudio** (RF-03; pré-requisito)
  - Teste: `tests/integration/test_faster_whisper_transcriber.py::test_decodifica_wav_gerado_por_codigo`. Vermelho esperado: `TypeError ... metadata_errors` com o `av` 19.
  - Código: `pyproject.toml` (`av>=16,<19`), `uv.lock`; esqueleto do transcritor.
  - Commit: `fix: fixa o PyAV abaixo da 19 por incompatibilidade com o faster-whisper`
- [x] **T3 — Arquivo que não é áudio** (RF-06, CA-04)
  - Teste: `::test_arquivo_que_nao_e_audio_lanca_invalid_audio`.
  - Código: `domain/errors.py` (`InvalidAudio`, `NoSpeechDetected`), tratamento de `av.error.FFmpegError`.
  - Commit: `feat: transcritor rejeita arquivo que não é áudio`
- [x] **T4 — Tradução dos segmentos em `Word`** (RF-03)
  - Testes: `::test_traduz_palavras_com_tempo_e_confianca`, `::test_remove_espaco_inicial_e_descarta_palavras_vazias`, `::test_limita_a_confianca_ao_intervalo_0_a_1`, `::test_duracao_vem_do_audio_decodificado`.
  - Commit: `feat: transcritor traduz segmentos do Whisper em Word`
- [x] **T5 — Prompt com os vícios e parâmetros** (RF-03, RF-04, CA-06)
  - Testes: `::test_initial_prompt_contem_os_vicios_configurados`, `::test_pede_portugues_e_timestamps_por_palavra`, `::test_montar_prompt_e_deterministico`.
  - Commit: `feat: initial_prompt do Whisper com os vícios de linguagem`
- [x] **T6 — Áudio sem fala** (RF-06, CA-03 com modelo falso)
  - Teste: `::test_resultado_sem_palavras_lanca_no_speech_detected`.
  - Commit: `feat: transcritor lança NoSpeechDetected sem palavras`
- [x] **T7 — Modelo carregado uma vez** (RF-05, CA-05)
  - Testes: `::test_carrega_o_modelo_uma_unica_vez_em_chamadas_seguidas`, `::test_carrega_o_modelo_uma_unica_vez_com_chamadas_simultaneas`, `::test_construir_o_transcritor_nao_carrega_o_modelo`.
  - Commit: `feat: carregamento preguiçoso e único do modelo`
- [x] **T8 — Fábrica a partir das Settings** (RF-03)
  - Teste: `::test_build_usa_modelo_e_compute_type_das_settings` (loader falso, sem baixar modelo).
  - Commit: `feat: build_whisper_transcriber`
- [ ] **T9 — Whisper real** (CA-02, CA-03; **depende da sua gravação**) — _parcial: silêncio feito; os dois testes de fala estão pulados até existir `fala_curta.webm`_
  - Testes (`@pytest.mark.whisper`, modelo `base`): `::test_silencio_gerado_por_codigo_lanca_no_speech_detected`, `::test_fala_curta_devolve_palavras_com_tempos_validos`, `::test_fala_curta_contem_a_frase_esperada`.
  - Spike: comparar `vad_filter` ligado e desligado; registrar a decisão em `implementation.md`.
  - Commit: `test: transcrição com Whisper real`
- [ ] **T10 — Fechamento** — _aguarda a fixture de fala (T9)_
  - `pytest` (com e sem `-m "not whisper"`), `ruff`, `mypy`, cobertura, checagem de camadas, `CLAUDE.md` (marcador `whisper`), portão 3 em `approval.md`.
