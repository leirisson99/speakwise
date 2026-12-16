# Tarefas — 002-comparacao-com-referencia

Pré-requisito: 001 concluída (usa `Word`, `InvalidValue`, `normalizar_texto` e `tests/builders.py`). Cada tarefa é um ciclo vermelho → verde → refatorar e termina em commit pequeno.

- [x] **T1 — `PracticeText` imutável** (RF-01; sem CA, teste de imutabilidade)
  - Teste: `test_practice_text.py::test_texto_de_treino_e_imutavel`.
  - Commit: `feat: entidade PracticeText`
- [x] **T2 — `ReferenceComparison` e seus value objects** (RF-06)
  - Testes: `test_reference_comparison.py::test_rejeita_wer_negativo`, `::test_rejeita_clareza_fora_de_0_a_1`, `::test_e_imutavel`.
  - Commit: `feat: ReferenceComparison imutável`
- [x] **T3 — Referência vazia** (CA-07)
  - Testes: `test_reference_comparator.py::test_referencia_vazia_lanca_erro`, `::test_referencia_so_com_pontuacao_lanca_erro`.
  - Código: `errors.py` (`EmptyReference`), esqueleto do `ReferenceComparator`.
  - Commit: `feat: ReferenceComparator rejeita referência vazia`
- [x] **T4 — Transcrição idêntica** (RF-02, CA-01)
  - Teste: `::test_transcricao_identica_tem_wer_0_e_clareza_1`.
  - Código: integração com `jiwer.process_words`.
  - Commit: `feat: ReferenceComparator calcula WER e clareza`
- [x] **T5 — Trocas** (RF-05, CA-02)
  - Testes: `::test_uma_palavra_trocada_em_10_da_wer_0_1`, `::test_troca_informa_esperada_falada_e_posicao`.
  - Commit: `feat: lista as trocas da comparação`
- [x] **T6 — Omissões** (RF-05, CA-03)
  - Testes: `::test_palavra_faltando_vira_omissao_e_nao_troca`.
  - Commit: `feat: lista as omissões da comparação`
- [x] **T7 — Inserções** (RF-05, CA-04)
  - Testes: `::test_palavra_a_mais_vira_insercao`.
  - Commit: `feat: lista as inserções da comparação`
- [x] **T8 — Normalização na comparação** (RF-03, CA-05)
  - Testes: `::test_diferenca_so_de_maiusculas_e_pontuacao_nao_conta`, `::test_acento_diferente_conta_como_troca`, `::test_palavra_que_vira_vazia_apos_normalizar_e_ignorada`.
  - Commit: `feat: normaliza texto antes de comparar`
- [x] **T9 — Clareza limitada a 0..1** (RF-04, CA-06)
  - Testes: `::test_muitas_insercoes_levam_a_wer_acima_de_1_e_clareza_0`.
  - Commit: `feat: limita a clareza ao intervalo 0 a 1`
- [x] **T10 — Nenhuma palavra falada** (borda do RF-02, sem CA novo)
  - Teste: `::test_sem_palavras_faladas_tudo_vira_omissao_com_wer_1`.
  - Commit: `test: cobre comparação sem palavras faladas`
- [x] **T11 — Refatoração e fechamento**
  - Separar a tradução dos blocos do `jiwer` em método privado, `pytest --cov` (domínio ≥ 90%), `ruff`, `mypy`, subagente `architecture-reviewer`; preencher o portão 3 em `approval.md` e pedir a sua aprovação.
