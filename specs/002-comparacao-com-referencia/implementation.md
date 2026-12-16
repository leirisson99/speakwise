# Implementação — 002-comparacao-com-referencia

Sem trabalho iniciado.

## T1 — `PracticeText` imutável (2026-12-15)

- Teste: `test_practice_text.py::test_texto_de_treino_e_imutavel`. Vermelho: `ModuleNotFoundError`. Verde: dataclass congelada com `id`, `titulo`, `conteudo`.

## T2 — `ReferenceComparison` e value objects (2026-12-15)

- Testes: `test_reference_comparison.py` (WER negativo, clareza fora de 0 a 1, WER acima de 1 aceito, guarda trocas/omissões/inserções, imutabilidade).
- Vermelho: `ModuleNotFoundError`. Verde: `Troca`, `Omissao`, `Insercao`, `ReferenceComparison`.

## T3 — Referência vazia (2026-12-15, CA-07)

- Testes: referência `""`, só espaços e só pontuação lançam `EmptyReference`.
- Vermelho: `ModuleNotFoundError: ...reference_comparator`. Verde: `EmptyReference` e esqueleto do `ReferenceComparator` (o resto levantava `NotImplementedError`, substituído na T4).

## T4 — WER e clareza (2026-12-15, CA-01)

- Teste: transcrição idêntica dá `wer == 0`, `clareza == 1` e listas vazias.
- Vermelho: `NotImplementedError`. Verde: normalização + `jiwer.process_words`; `clareza = max(0, 1 - wer)`.

## T5 — Trocas (2026-12-15, CA-02)

- Testes: uma troca em 10 dá WER 0,1; a troca informa posição, esperada e falada.
- Vermelho: 1 falha (`trocas == ()`). Verde: tradução dos blocos `substitute` do alinhamento.

## T6 e T7 — Omissões e inserções (2026-12-15, CA-03 e CA-04)

- Testes: palavra faltando vira omissão (e não troca); palavra a mais vira inserção na posição da palavra seguinte da referência.
- Vermelho: 2 falhas. Verde: blocos `delete` e `insert`.

## T8, T9 e T10 — Normalização, limite da clareza e sem fala (2026-12-15, CA-05 e CA-06)

- Testes: maiúsculas e pontuação não contam; acento diferente conta como troca; palavra que vira vazia é ignorada; hífen conta como duas palavras dos dois lados; WER 5 limita a clareza em 0; sem palavras faladas dá WER 1 com tudo em omissões.
- **Sem vermelho:** os seis passaram de primeira porque a T4 já normaliza e limita a clareza. São testes de caracterização que travam o comportamento.

## T11 — Refatoração e fechamento (2026-12-15)

- Refatoração: tradução dos blocos do `jiwer` extraída para `_diferencas`, com um acumulador `_Diferencas`; testes continuaram verdes.
- Resultado: 89 testes passando no backend; `ruff`, `ruff format --check` e `mypy --strict` limpos; cobertura de `domain/` em 100%.
- Camadas por grep: `domain` só importa do próprio `domain`; `jiwer` é a única biblioteca externa do domínio (decisão do plano, ponto 1).
- Não executado: o subagente `architecture-reviewer`.
- Desvio do plano: nenhum. Nome `EmptyReference` em vez de `ReferenciaVazia`, como já registrado no plano.
