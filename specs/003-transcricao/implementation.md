# Implementação — 003-transcricao

Sem trabalho iniciado.

## T1 — Porta `Transcriber` e `FakeTranscriber` (2026-12-15)

- Testes: `tests/unit/application/test_fake_transcriber.py` (devolve as palavras configuradas, lança o erro configurado, registra os caminhos, rejeita duração negativa).
- Vermelho: `ModuleNotFoundError: speakwise.application.ports.transcriber`.
- Verde: `Transcricao` e `Transcriber` (`Protocol`) em `application/ports/transcriber.py`; `NoSpeechDetected` e `InvalidAudio` em `domain/errors.py` (antecipados da T3, porque o fake os usa); `FakeTranscriber` em `tests/fakes.py`.
- Refatoração: ordenação de imports pelo `ruff --fix`.
