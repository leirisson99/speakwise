# Plano — 003-transcricao

Base: spec aprovada em 2026-12-15. Depende da 001 (`Word`, `SpeechConfig`, `InvalidValue`) e da 000 (`Settings`, `SpeakwiseError`).

## Visão geral

```
application/ports/transcriber.py      Transcriber (Protocol) + Transcricao
            ▲
infrastructure/transcription/faster_whisper_transcriber.py
   ├── decode_audio (PyAV)  ──► InvalidAudio
   ├── SpeechModel (Protocol mínimo sobre WhisperModel)
   └── Word (domain)        ──► NoSpeechDetected quando não há palavras
```

O domínio e a aplicação não conhecem o Whisper. O adaptador só devolve `Word` e `Transcricao`.

## Portas, classes e funções

| Item | Camada / arquivo | Responsabilidade |
| --- | --- | --- |
| `Transcricao` | application/ports/transcriber.py | `palavras: tuple[Word, ...]`, `duracao_s`. Valida `duracao_s >= 0`. |
| `Transcriber` (`Protocol`) | idem | `transcrever(caminho_audio: Path) -> Transcricao`. |
| `NoSpeechDetected`, `InvalidAudio` | domain/errors.py | Erros de domínio (mapeados para HTTP na 004). |
| `FakeTranscriber` | tests/fakes.py | Devolve uma `Transcricao` fixa ou lança o erro configurado. Reaproveitado pela 004. |
| `montar_prompt(vicios)` | infrastructure/transcription/faster_whisper_transcriber.py | Função pura que monta o `initial_prompt`. |
| `SpeechModel` (`Protocol`) | idem | Subconjunto de `WhisperModel.transcribe` que usamos; permite um modelo falso nos testes. |
| `FasterWhisperTranscriber` | idem | Decodifica o áudio, chama o modelo, traduz segmentos em `Word`, carrega o modelo uma única vez. |
| `build_whisper_transcriber(settings, config)` | idem | Fábrica de composição: lê modelo e `compute_type` das `Settings`, vícios da `SpeechConfig`. |

`FasterWhisperTranscriber(model_loader, vicios)` recebe uma função que carrega o modelo, em vez do modelo pronto. Assim o carregamento é preguiçoso (RF-05), o construtor não toca disco nem rede, e o teste injeta um modelo falso.

## Decisões de design

- **Decodificar antes de transcrever.** O adaptador chama `faster_whisper.decode_audio` e passa o vetor ao modelo. Isso separa "arquivo inválido" (`InvalidAudio`, capturando `av.error.FFmpegError`, uma exceção específica) de "áudio sem fala" e dá a duração (`len(vetor) / 16000`) sem depender do modelo.
- **Carregamento único e seguro com threads.** O FastAPI roda rotas síncronas em threads; um `threading.Lock` protege o carregamento do modelo e a transcrição, para duas requisições seguidas não carregarem o modelo duas vezes nem usarem o modelo ao mesmo tempo. Num app pessoal, serializar é aceitável.
- **`initial_prompt`** contém os vícios (RF-04). Comentário no código: sem isso o Whisper tende a "limpar" hesitações como "hum" e "né", e perderíamos exatamente o que medimos.
- **Parâmetros do Whisper:** `language="pt"`, `word_timestamps=True`, `vad_filter=True` como ponto de partida. **Risco:** o filtro de voz pode cortar hesitações curtas. A T9 compara com e sem filtro usando a sua gravação; se perder vícios, o plano passa a usar `vad_filter=False` e descartar segmentos por `no_speech_prob`, registrando o desvio.
- **Tradução para `Word`:** remove o espaço inicial que o Whisper põe nas palavras, descarta palavras vazias e limita a probabilidade ao intervalo 0 a 1 (erro de ponto flutuante não pode derrubar a validação do `Word`).
- **Sem fala:** qualquer resultado sem palavras vira `NoSpeechDetected`.
- **Modelo nos testes:** `base`, que já está no cache local (Hugging Face), para não baixar nada. Em produção o padrão continua `small` (~460 MB, baixado na primeira execução real).

## Dependências novas ou alteradas

- **Fixar `av>=16,<19` no `pyproject.toml`.** Justificativa: o `faster-whisper` 1.2.1 chama `av.open(..., metadata_errors=...)`, argumento removido no PyAV 19; com o 19.1.0 que o `uv` instalou, toda transcrição falha com `TypeError` (verificado). As versões 16, 17 e 18 aceitam o argumento (verificado em ambiente isolado). Nenhum pacote novo; só um limite de versão de uma dependência transitiva.
- Novo marcador `whisper` no pytest, para os testes que carregam um modelo real e podem ser excluídos com `-m "not whisper"`.

## Arquivos

Criados: `application/ports/transcriber.py`, `infrastructure/transcription/faster_whisper_transcriber.py`, `tests/fakes.py`, `tests/unit/application/test_fake_transcriber.py`, `tests/integration/test_faster_whisper_transcriber.py`, `tests/fixtures/fala_curta.webm` e `fala_curta.txt` (fornecidos por você).

Alterados: `domain/errors.py`, `pyproject.toml`, `uv.lock`, `CLAUDE.md` (nota sobre o marcador `whisper`).

## Estratégia de testes

- **Sem modelo real** (rápidos): decodificação de um WAV gerado por código com `wave` (silêncio ou tom), `FakeSpeechModel` para a tradução, o prompt, o carregamento único e a ausência de palavras. Ficam em `tests/integration/` porque tocam disco e PyAV.
- **Com modelo real** (marcador `whisper`): silêncio gerado por código → `NoSpeechDetected` (CA-03); `fala_curta.webm` → palavras com tempos válidos e a frase esperada contida na transcrição (CA-02).
- CA-01 fecha com o `FakeTranscriber`; o uso dentro de um caso de uso é exercitado na 004.

## Riscos

| Risco | Mitigação |
| --- | --- |
| PyAV novo quebrar o `faster-whisper` | Limite `av<19` e um teste de decodificação que falha de forma clara. |
| VAD cortar hesitações | Comparação na T9 com a sua gravação; plano B descrito acima. |
| Fixture de fala ausente | **Preciso da sua gravação.** Sem ela, o teste de fala é pulado com motivo explícito e a 003 não passa pelo portão 3. |
| Whisper alucinar texto em silêncio | CA-03 com modelo real; se falhar, filtrar por `no_speech_prob`. |
| Primeira execução baixar o `small` (~460 MB) | Avisado aqui; o download é feito pelo `faster-whisper` na primeira transcrição real. |
