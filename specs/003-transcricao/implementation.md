# Implementação — 003-transcricao

Sem trabalho iniciado.

## T1 — Porta `Transcriber` e `FakeTranscriber` (2026-12-15)

- Testes: `tests/unit/application/test_fake_transcriber.py` (devolve as palavras configuradas, lança o erro configurado, registra os caminhos, rejeita duração negativa).
- Vermelho: `ModuleNotFoundError: speakwise.application.ports.transcriber`.
- Verde: `Transcricao` e `Transcriber` (`Protocol`) em `application/ports/transcriber.py`; `NoSpeechDetected` e `InvalidAudio` em `domain/errors.py` (antecipados da T3, porque o fake os usa); `FakeTranscriber` em `tests/fakes.py`.
- Refatoração: ordenação de imports pelo `ruff --fix`.

## T2 — Fixar o PyAV e decodificar áudio (2026-12-15)

- Teste: `tests/integration/test_faster_whisper_transcriber.py::test_decodifica_wav_gerado_por_codigo` (WAV de silêncio gerado por `wave`, helper em `tests/audio_fixtures.py`).
- Vermelho: `TypeError: open() got an unexpected keyword argument 'metadata_errors'`, com o `av` 19.1.0.
- Verde: `av>=16,<19` no `pyproject.toml` (`uv sync` instalou o 18.1.1) e `decodificar_audio` em `faster_whisper_transcriber.py`.
- Apoio: override do mypy para `faster_whisper` (sem tipos publicados); o valor retornado é anotado no adaptador.

## T3 — Arquivo que não é áudio (2026-12-15)

- Testes: `test_arquivo_que_nao_e_audio_lanca_invalid_audio` (texto e arquivo vazio).
- Vermelho: `av.error.InvalidDataError` vazando do PyAV.
- Verde: `decodificar_audio` captura `av.error.FFmpegError` (exceção específica, não `Exception`) e lança `InvalidAudio`. `NoSpeechDetected` e `InvalidAudio` já existiam desde a T1.

## T4 — Tradução dos segmentos em `Word` (2026-12-15)

- Testes: palavras com tempo e confiança, remoção do espaço inicial e descarte de palavras vazias, confiança limitada a 0..1, segmento sem palavras ignorado, duração vinda do áudio decodificado. Doubles: `FakeSpeechModel`, `FakeWhisperSegment`, `FakeWhisperWord` em `tests/fakes.py`.
- Vermelho: `ImportError: cannot import name 'FasterWhisperTranscriber'`.
- Verde: `FasterWhisperTranscriber(model_loader, vicios)` com `SpeechModel` (`Protocol` mínimo). O `initial_prompt` entrou provisório (`""`) e a T5 o preenche.
- Extra além do plano: teste do segmento sem palavras (`words=None`).

## T5 — Prompt com os vícios e parâmetros (2026-12-15)

- Testes: prompt contém os vícios configurados, pede `language="pt"` e `word_timestamps=True`, `montar_prompt` determinístico e vazio sem vícios.
- Vermelho: `ImportError: cannot import name 'montar_prompt'`.
- Verde: `montar_prompt` (vícios ordenados; comentário explica por que o prompt existe) e o transcritor o repassa ao modelo.

## T6 — Áudio sem fala (2026-12-15)

- Testes: sem segmentos, segmento sem palavras e palavra só de espaço lançam `NoSpeechDetected` (modelo falso).
- Vermelho: 3 falhas (o transcritor devolvia uma transcrição vazia). Verde: `NoSpeechDetected` quando não há palavras.

## T7 — Modelo carregado uma vez (2026-12-15)

- Testes: construir não carrega o modelo, chamadas seguidas carregam uma vez, quatro chamadas simultâneas (threads) carregam uma vez.
- Vermelho: 2 falhas (o carregador era chamado a cada transcrição); o teste de construção já passava.
- Verde: modelo guardado no primeiro uso e `threading.Lock` em volta do carregamento e da transcrição. Os segmentos do `faster-whisper` são um gerador preguiçoso, então são consumidos dentro da trava.
- Verificado repetindo o teste de threads 3 vezes sem falhas.

## T8 — Fábrica a partir das Settings (2026-12-15)

- Testes: `build_whisper_transcriber` usa modelo e `compute_type` das `Settings` (classe de modelo falsa; nada é baixado nem carregado na construção) e passa os vícios da `SpeechConfig` ao prompt.
- Vermelho: `ImportError: cannot import name 'build_whisper_transcriber'`.
- Verde: fábrica com a classe do modelo injetável (padrão `WhisperModel`), `device="cpu"`.

## T9 — Whisper real (2026-12-15) — **parcial**

- Testes: `tests/integration/test_whisper_real.py` (marcadores `integration` e `whisper`, modelo `base` do cache local com `local_files_only=True`). Silêncio gerado por código lança `NoSpeechDetected` (CA-03, **passa**). Os dois testes de fala (CA-02) estão escritos e **pulados** com motivo explícito, porque faltam `tests/fixtures/fala_curta.webm` e `fala_curta.txt`.
- Sem vermelho no silêncio: passou de primeira, porque a T6 já lança `NoSpeechDetected` e o Whisper não devolveu segmentos. É teste de caracterização.
- Spike do `vad_filter` (parcial): em silêncio digital, `base` não devolve segmentos nem com o filtro ligado nem desligado. A comparação que importa (o filtro cortar "hum" e "né"?) exige a gravação com hesitações. Decisão pendente: manter `vad_filter=True`.
- Marcador `whisper` registrado no `pyproject.toml`.
- **Pendente do usuário:** gravar ~5 s de fala em português, de preferência com um "hum" ou "né", e escrever a frase em `fala_curta.txt`.
