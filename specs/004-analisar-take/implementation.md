# Implementação — 004-analisar-take


# Implementação — diário (2026-12-15)

## T1 — `SecondSample` (CA-07 no domínio)

- Testes: `tests/unit/domain/test_second_sample.py` (cada uma das seis proporções rejeita < 0 e > 1, aceita 0 e 1, segundo negativo, imutabilidade).
- Vermelho: `ModuleNotFoundError: ...second_sample`. Verde: dataclass congelada que valida os campos num laço sobre `fields(self)`.

## T2 — `TakeLimits` e `PracticeSession`

- Testes: `test_take_limits.py` (padrão 300 s, rejeita limite não positivo) e `test_practice_session.py` (duração negativa, data sem fuso, imutabilidade).
- Vermelho: `ModuleNotFoundError` nos dois módulos. Verde: `TakeLimits` e `PracticeSession`.
- Apoio: `amostra(...)` e `sessao(...)` em `tests/builders.py`.
- Extra além do plano: `PracticeSession` rejeita `criada_em` sem fuso horário, para a serialização ISO ser sempre inequívoca.
