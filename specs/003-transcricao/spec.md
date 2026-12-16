# 003 — Transcrição

## Contexto

Porta `Transcriber` na camada `application` e adaptador `FasterWhisperTranscriber` na infraestrutura. Devolve palavras com tempo e confiança no formato `Word` da spec 001.

## Requisitos

- **RF-01** Porta `Transcriber` (`Protocol`): `transcrever(caminho_audio: Path) -> Transcricao`, com `palavras: list[Word]` e `duracao_s`.
- **RF-02** `FakeTranscriber` escrito à mão para os testes de aplicação.
- **RF-03** `FasterWhisperTranscriber`: modelo e tipo de computação vêm das `Settings` (`small`, `int8`), idioma `pt`, timestamps por palavra ligados.
- **RF-04** O `initial_prompt` do Whisper contém os vícios de linguagem da `SpeechConfig`, para o modelo não "limpar" as hesitações. O motivo fica em comentário no código.
- **RF-05** O modelo carrega uma vez e é reutilizado (carregamento preguiçoso na primeira transcrição).
- **RF-06** Áudio sem fala devolve `NoSpeechDetected`; arquivo ilegível devolve `InvalidAudio`. Ambos são exceções de domínio.

## Critérios de aceite

- **CA-01** Dado o `FakeTranscriber` com palavras fixas, quando um caso de uso o chama, então recebe essas palavras (teste unitário).
- **CA-02** Dado um áudio curto de fala em `tests/fixtures`, quando transcrito com o Whisper real, então devolve palavras com `inicio <= fim` e confiança entre 0 e 1 (integração, marcador `integration`).
- **CA-03** Dado áudio de silêncio, então lança `NoSpeechDetected` (integração).
- **CA-04** Dado arquivo que não é áudio, então lança `InvalidAudio`.
- **CA-05** Dadas duas chamadas seguidas, então o modelo é carregado uma única vez.
- **CA-06** Dado o adaptador, então o `initial_prompt` enviado contém os vícios configurados.

## Questões em aberto

1. Formato do áudio vindo do navegador: `webm/opus` do MediaRecorder. O `faster-whisper` lê via ffmpeg/PyAV; confirmar no plano se precisa de ffmpeg no sistema.
2. Quem fornece o áudio de fixture? Proponho gravar 5 s seu e um de silêncio gerado por código.

## Fora de escopo

Escolha dinâmica de modelo, GPU, streaming de transcrição.

## Resolução das questões em aberto (2026-12-15, ao escrever o plano)

1. **ffmpeg:** não é necessário no sistema. O PyAV, dependência do `faster-whisper`, traz as bibliotecas de decodificação (verificado com um `webm/opus`). Atenção: o `faster-whisper` 1.2.1 é incompatível com o PyAV 19; o plano fixa `av>=16,<19`.
2. **Fixture de fala:** continua dependendo de uma gravação sua de uns 5 s (`webm`) com a frase escrita ao lado. O áudio de silêncio é gerado por código.
