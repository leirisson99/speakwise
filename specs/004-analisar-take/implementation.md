# Implementação — 004-analisar-take


# Implementação — diário (2026-12-15)

## T1 — `SecondSample` (CA-07 no domínio)

- Testes: `tests/unit/domain/test_second_sample.py` (cada uma das seis proporções rejeita < 0 e > 1, aceita 0 e 1, segundo negativo, imutabilidade).
- Vermelho: `ModuleNotFoundError: ...second_sample`. Verde: dataclass congelada que valida os campos num laço sobre `fields(self)`.
