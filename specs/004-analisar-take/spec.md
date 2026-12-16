# 004 — Analisar take

## Contexto

Primeiro fluxo ponta a ponta: o frontend envia o áudio (e opcionalmente o texto de referência e as amostras corporais), o backend transcreve, calcula as métricas de fala e a clareza, salva a sessão e devolve o resultado. Reúne as portas `SessionRepository`, `AudioStorage`, `TextCatalog` e `Clock`.

## Requisitos

- **RF-01** `SecondSample` (value object): `segundo` (≥ 0) e proporções de 0 a 1 por segundo: `contato_visual`, `cabeca_baixa`, `maos_visiveis`, `gestos`, `postura`, `sorriso`. Contrato do JSON corporal; o cálculo é da spec 006.
- **RF-02** `PracticeSession` (entidade): `id`, `criada_em`, `texto_id` opcional, `duracao_s`, `SpeechMetrics`, `ReferenceComparison` opcional, `amostras_corporais`, `caminho_audio`.
- **RF-03** Caso de uso `AnalyzeTake`: salva o áudio, transcreve, analisa a fala, compara com a referência se houver `texto_id`, persiste e devolve a sessão. Recebe as portas pelo construtor.
- **RF-04** Casos de uso `GetSession` e `ListPracticeTexts`.
- **RF-05** `SqliteSessionRepository` atrás da porta `SessionRepository`; esquema criado na inicialização.
- **RF-06** `LocalAudioStorage` grava em `AUDIO_STORAGE_DIR` com nome gerado pelo sistema, nunca pelo cliente.
- **RF-07** `TextCatalog`: textos de treino lidos de um arquivo JSON versionado no repositório.
- **RF-08** Rotas: `POST /sessions` (multipart: `audio`, `texto_id` opcional, `corpo` opcional com JSON de `SecondSample`), `GET /sessions/{id}`, `GET /textos`.
- **RF-09** Tradução de erros na camada `api`: `NoSpeechDetected` → 422, `InvalidAudio` → 415, `PracticeTextNotFound` e `SessionNotFound` → 404, amostras inválidas → 422.
- **RF-10** O vídeo nunca chega ao backend: a rota rejeita partes que não sejam áudio.

## Critérios de aceite

- **CA-01** Dado `FakeTranscriber` e repositório em memória, quando `AnalyzeTake` roda com texto de referência, então a sessão salva tem métricas de fala e clareza.
- **CA-02** Dado `AnalyzeTake` sem `texto_id`, então a sessão não tem comparação e não falha.
- **CA-03** Dado `texto_id` inexistente, então lança `PracticeTextNotFound` e nada é salvo.
- **CA-04** Dado `NoSpeechDetected` do transcritor, então nada é persistido e o erro sobe.
- **CA-05** Dada uma sessão salva no SQLite temporário, quando buscada pelo id, então volta igual (integração).
- **CA-06** Dado `POST /sessions` válido via `TestClient` com dependências falsas, então 201 e corpo com `id`, `ritmo_ppm`, `vicios`, `clareza`.
- **CA-07** Dado `SecondSample` com proporção fora de 0 a 1, então 422.
- **CA-08** Dado envio de arquivo de vídeo, então 415.
- **CA-09** Dado `GET /sessions/{id}` inexistente, então 404 com `{"erro": ...}`.
- **CA-10** Dado `GET /textos`, então devolve a lista do catálogo.

## Decisões propostas

- `Clock` como porta para `criada_em`, mantendo os testes unitários sem relógio.
- Identificador: UUID4.
- Resultado devolvido de forma síncrona (take curto, transcrição local de poucos segundos).
- Catálogo em `backend/textos/textos.json`, versionado (a pasta `backend/data/` é ignorada pelo git).

## Questões em aberto

1. Os seis campos de `SecondSample` e a semântica "proporção dos quadros do segundo" estão certos? `gestos` fica como intensidade de movimento de 0 a 1.
2. Duração máxima do take (proponho 5 min) e tamanho máximo do áudio (proponho 25 MB).
3. Quer manter o áudio gravado depois da análise? Proponho sim, para reanálise, com limpeza manual.

## Fora de escopo

Momentos (007), feedback do LLM (008), listagem de sessões (009), autenticação.

## Adendo após o portão 1 (2026-12-15)

Ao escrever o plano, tratei como decisões os padrões propostos nas questões 2 e 3, que a aprovação deixou valer. Isso cria comportamento que as RF/CA acima não descreviam, então fica registrado aqui. **Peço confirmação, ou ajuste, no portão 2.**

- **RF-11** Duração máxima do take: 300 s (configurável em `MAX_TAKE_SECONDS`). Acima disso, `TakeTooLong` → 422, e o áudio salvo é removido.
- **RF-12** Tamanho máximo do áudio: 25 MB (configurável em `MAX_AUDIO_MB`). Acima disso, `AudioTooLarge` → 413, sem salvar nada.
- **RF-13** O áudio é mantido depois da análise, sem limpeza automática.
- **CA-11** Dado um take mais longo que o limite, então 422, nada é persistido e o arquivo de áudio não permanece.
- **CA-12** Dado um upload maior que o limite, então 413 e nenhum arquivo é gravado.
