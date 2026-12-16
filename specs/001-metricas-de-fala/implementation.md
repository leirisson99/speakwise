# Implementação — 001-metricas-de-fala

Sem trabalho iniciado.

## T1 — `Word` valida suas invariantes (2026-12-15)

- Testes: `tests/unit/domain/test_word.py` (fim antes do início, confiança fora de 0 a 1, limites 0 e 1, duração zero, imutabilidade).
- Vermelho: `ModuleNotFoundError: speakwise.domain.value_objects.word`.
- Verde: `domain/errors.py` (`InvalidValue`), `domain/value_objects/word.py`.
- Apoio: `tests/builders.py` (`palavra`, `palavras_em_sequencia`).
- Decisão no caminho: `N818` (sufixo `Error`) desligada no `pyproject.toml`, porque o CLAUDE.md nomeia erros de domínio sem o sufixo (`NoSpeechDetected`).
- Testes extras além do plano: duração zero e imutabilidade.

## T2 — Normalização de texto (2026-12-15)

- Testes: `test_normalization.py` (maiúsculas e pontuação, espaços, acentos mantidos, acentos decompostos, hífen vira separador).
- Vermelho: `ModuleNotFoundError: speakwise.domain.services.normalization`.
- Verde: `normalizar_texto` (NFC, minúsculas, regex de pontuação, colapso de espaços). Teste extra além do plano: pontuação entre palavras.

## T3 — `SpeechConfig` (2026-12-15)

- Testes: `test_speech_config.py` (padrões da spec, pausa não positiva, faixa invertida; extra: confiança mínima fora de 0 a 1).
- Vermelho: `ModuleNotFoundError: ...speech_config`.
- Verde: `SpeechConfig` congelada, validada no `__post_init__`; lista padrão em `VICIOS_PADRAO`.

## T4 — `SpeechMetrics` e value objects (2026-12-15)

- Testes: `test_speech_metrics.py` (total de vícios, ritmo negativo, pausa invertida, duração da pausa, quantidade mínima do vício, imutabilidade).
- Vermelho: `ModuleNotFoundError: ...speech_metrics`.
- Verde: `FaixaRitmo`, `Pausa`, `VicioContado`, `SpeechMetrics`. Coleções são `tuple`.
- Extras além do plano: `duracao_s` da pausa e quantidade mínima do vício.

## T5 — Ritmo e entrada vazia (2026-12-15)

- Testes: 120 palavras em 60 s dão 120 ppm (CA-01); sem palavras dá métricas zeradas (CA-06); duração zero não divide por zero; ritmo vai do início da primeira ao fim da última.
- Vermelho: `ModuleNotFoundError: ...speech_analyzer`. Verde: `SpeechAnalyzer` só com o ritmo.
- Helper: `palavras_em_um_minuto` em `tests/builders.py` (n palavras entre 0,0 e 60,0 s, ritmo exato).
- Refatoração: um teste parametrizado difícil de ler foi trocado por um teste direto.

## T6 — Faixa do ritmo (2026-12-15)

- Testes: abaixo (100, 129), dentro (130, 150, 170), acima (171, 200) e faixa vinda de outra `SpeechConfig`.
- Vermelho: 8 falhas (`faixa_ritmo` era `None`). Verde: `_faixa`; os limites 130 e 170 contam como dentro; ritmo 0 dá `None`.

## T7 — Vícios (2026-12-15)

- Testes: contagem por termo, "Né?" com maiúscula e pontuação, só os vícios da config, vício da config com maiúscula, ordem (quantidade desc, termo asc), fala sem vícios.
- Vermelho: 5 falhas. Verde: `_vicios` com `Counter` sobre `normalizar_texto`; o conjunto da config também é normalizado.

## T8 — Pausas longas (2026-12-15)

- Testes: 0,8 s é longa (CA-04), 0,79 s não, palavras sobrepostas não formam pausa, limite vindo da config.
- Verde: `_pausas_longas`, com o intervalo arredondado a milissegundos (comentário no código explica o porquê).

## T9 — Palavras pouco claras (2026-12-15)

- Testes: 0,49 é pouco clara, 0,5 não (CA-05), guarda texto, tempo e confiança.
- Verde: `_pouco_claras` (estritamente menor que a confiança mínima).

## T10 — Refatoração e fechamento (2026-12-15)

- Refatoração: `zip(..., strict=False)` trocado por `itertools.pairwise` (RUF007), com os testes verdes. O `SpeechAnalyzer` já tem um método privado por métrica.
- Resultado: 68 testes passando no backend; `ruff check`, `ruff format --check` e `mypy --strict` limpos.
- Cobertura: 100% em `domain/` (nenhuma linha sem cobrir).
- Camadas por grep: `domain` só importa do próprio `domain`; sem `print` nem `except Exception`.
- Não executado: o subagente `architecture-reviewer`.
- Pontos de atenção para a sua revisão: ritmo 0 (sem palavras ou duração zero) devolve `faixa_ritmo = None`; `VicioContado.termo` sai normalizado (minúsculo, sem pontuação).
