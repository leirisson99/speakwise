# Tarefas — 001-metricas-de-fala

Pré-requisito: 000 concluída (usa `SpeakwiseError`). Cada tarefa é um ciclo vermelho → verde → refatorar e termina em commit pequeno.

- [x] **T1 — `Word` valida suas invariantes** (RF-01, CA-07)
  - Testes: `test_word.py::test_rejeita_fim_antes_do_inicio`, `::test_rejeita_confianca_fora_de_0_a_1`, `::test_aceita_confianca_nos_limites`.
  - Código: `errors.py` (`InvalidValue`), `value_objects/word.py`.
  - Commit: `feat: value object Word com validação`
- [x] **T2 — Normalização de texto** (apoio ao CA-03)
  - Testes: `test_normalization.py::test_ignora_maiusculas_e_pontuacao`, `::test_colapsa_espacos`, `::test_mantem_acentos`, `::test_unifica_acentos_decompostos`.
  - Commit: `feat: normalizar_texto`
- [x] **T3 — `SpeechConfig` com padrões e validação** (RF-02)
  - Testes: `test_speech_config.py::test_padroes_da_spec`, `::test_rejeita_pausa_longa_nao_positiva`, `::test_rejeita_faixa_de_ritmo_invertida`.
  - Commit: `feat: SpeechConfig com padrões da spec`
- [x] **T4 — `SpeechMetrics` e seus value objects** (RF-04)
  - Testes: `test_speech_metrics.py::test_total_de_vicios_soma_as_quantidades`, `::test_rejeita_ritmo_negativo`, `::test_rejeita_pausa_com_fim_antes_do_inicio`, `::test_e_imutavel`.
  - Commit: `feat: SpeechMetrics imutável`
- [x] **T5 — Ritmo e entrada vazia** (RF-03, CA-01, CA-06)
  - Testes: `test_speech_analyzer.py::test_120_palavras_em_60_segundos_dao_120_ppm`, `::test_sem_palavras_devolve_metricas_zeradas`, `::test_duracao_zero_nao_divide_por_zero`.
  - Código: `services/speech_analyzer.py` (só ritmo).
  - Commit: `feat: SpeechAnalyzer calcula o ritmo`
- [x] **T6 — Faixa do ritmo** (RF-02, decisão da spec)
  - Testes: `::test_ritmo_abaixo_da_faixa`, `::test_ritmo_dentro_da_faixa`, `::test_ritmo_acima_da_faixa`, `::test_limites_da_faixa_contam_como_dentro`.
  - Commit: `feat: classifica o ritmo em abaixo, dentro ou acima`
- [x] **T7 — Vícios de linguagem** (RF-03, CA-02, CA-03, CA-08)
  - Testes: `::test_conta_ne_e_tipo_como_vicios_por_termo`, `::test_ne_com_maiuscula_e_pontuacao_conta_como_vicio`, `::test_usa_so_os_vicios_da_config`, `::test_ordena_por_quantidade_e_depois_por_termo`.
  - Commit: `feat: SpeechAnalyzer conta vícios de linguagem`
- [x] **T8 — Pausas longas** (RF-03, CA-04)
  - Testes: `::test_pausa_de_0_8_segundos_e_longa`, `::test_pausa_de_0_79_segundos_nao_e_longa`, `::test_palavras_sobrepostas_nao_formam_pausa`.
  - Commit: `feat: SpeechAnalyzer detecta pausas longas`
- [x] **T9 — Palavras pouco claras** (RF-03, CA-05)
  - Testes: `::test_confianca_0_49_e_pouco_clara`, `::test_confianca_0_5_nao_e_pouco_clara`, `::test_pouco_clara_guarda_texto_e_tempo`.
  - Commit: `feat: SpeechAnalyzer aponta palavras pouco claras`
- [x] **T10 — Refatoração e fechamento**
  - Revisar o `SpeechAnalyzer` (um método por métrica), `pytest --cov` (domínio ≥ 90%), `ruff`, `mypy`, subagente `architecture-reviewer`; preencher o portão 3 em `approval.md` e pedir a sua aprovação.
