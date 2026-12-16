# Plano — 004-analisar-take

Base: spec aprovada em 2026-12-15, mais o adendo (RF-11 a RF-13, CA-11 e CA-12) que aguarda a sua confirmação neste portão. Depende da 001, 002 e 003.

## Visão geral

```
api/routes/sessions.py, texts.py ──► Container (api/dependencies.py)
                                         │
              AnalyzeTake ◄──────────────┘  GetSession   ListPracticeTexts
                  │  ports: Transcriber · AudioStorage · SessionRepository
                  │         TextCatalog · Clock · IdGenerator
                  ▼  regras: SpeechAnalyzer · ReferenceComparator · TakeLimits
infrastructure: FasterWhisperTranscriber · LocalAudioStorage · SqliteSessionRepository
                JsonTextCatalog · SystemClock · UuidIdGenerator
```

### Fluxo de `AnalyzeTake.executar`

1. Se há `texto_id`, busca o texto; inexistente → `PracticeTextNotFound` (nada foi salvo ainda).
2. Salva o áudio (`AudioStorage`) e obtém o caminho.
3. Transcreve. Se falhar com erro de domínio (`NoSpeechDetected`, `InvalidAudio`), remove o áudio e relança.
4. Se a duração passar do limite, remove o áudio e lança `TakeTooLong`.
5. Calcula as métricas de fala e, havendo texto, a comparação com a referência.
6. Monta `PracticeSession` (id e data vêm das portas), persiste e devolve.

## Domínio

| Item | Arquivo | Responsabilidade |
| --- | --- | --- |
| `SecondSample` | value_objects/second_sample.py | `segundo` (≥ 0) e seis proporções de 0 a 1. Contrato do JSON corporal. |
| `TakeLimits` | value_objects/take_limits.py | Configuração do domínio: duração máxima (300 s). |
| `PracticeSession` | entities/practice_session.py | `id`, `criada_em`, `texto_id`, `duracao_s`, `metricas_fala`, `comparacao`, `amostras_corporais`, `caminho_audio`. Valida `duracao_s >= 0`. |
| `PracticeTextNotFound`, `SessionNotFound`, `TakeTooLong`, `InvalidBodySamples`, `AudioTooLarge` | errors.py | Erros de domínio. |

`caminho_audio` é `str` (o domínio não usa `Path` como recurso de disco).

## Aplicação

| Item | Arquivo | Responsabilidade |
| --- | --- | --- |
| `AudioStorage` | ports/audio_storage.py | `salvar(conteudo: bytes, extensao: str) -> Path`, `remover(caminho: Path) -> None`. |
| `SessionRepository` | ports/session_repository.py | `salvar(sessao)`, `buscar(id) -> PracticeSession \| None`. A 009 acrescenta `listar`. |
| `TextCatalog` | ports/text_catalog.py | `listar() -> Sequence[PracticeText]`, `buscar(id) -> PracticeText \| None`. |
| `Clock` | ports/clock.py | `agora() -> datetime` (UTC, com fuso). |
| `IdGenerator` | ports/id_generator.py | `novo_id() -> str`. Mantém os testes sem aleatoriedade. |
| `AnalyzeTakeInput` | dto/analyze_take.py | `audio: bytes`, `extensao_audio`, `texto_id`, `amostras_corporais`. |
| `AnalyzeTakePorts` | use_cases/analyze_take.py | Agrupa as seis portas. |
| `AnalyzeTakeRules` | idem | Agrupa `SpeechAnalyzer`, `ReferenceComparator` e `TakeLimits`. |
| `AnalyzeTake` | idem | Orquestra o fluxo acima. Construtor com 2 parâmetros (os dois grupos), respeitando o limite de 3. |
| `GetSession`, `ListPracticeTexts` | use_cases/ | Uma consulta cada; `GetSession` lança `SessionNotFound`. |

`Clock` e `IdGenerator` não estão na lista de portas do CLAUDE.md; entram porque relógio e aleatoriedade não podem existir em teste unitário.

## Infraestrutura

| Item | Arquivo | Responsabilidade |
| --- | --- | --- |
| `SqliteSessionRepository` | persistence/sqlite_session_repository.py | `sqlite3` da biblioteca padrão, uma conexão por operação (rotas rodam em threads). Cria a tabela e o índice de `criada_em` na construção. |
| `SessionRecordMapper` | persistence/session_record_mapper.py | Converte `PracticeSession` de e para linha: colunas simples para id, data, texto e duração; JSON para métricas de fala, comparação e amostras. Uma razão para mudar: o formato de armazenamento. |
| `LocalAudioStorage` | storage/local_audio_storage.py | Grava em `AUDIO_STORAGE_DIR` com nome gerado (uuid) e extensão sanitizada; `remover` só apaga dentro da pasta. |
| `JsonTextCatalog` | catalog/json_text_catalog.py | Lê `backend/textos/textos.json` (versionado). Pasta nova `infrastructure/catalog/`. |
| `SystemClock`, `UuidIdGenerator` | clock.py, ids.py | Adaptadores triviais. |
| `Settings` | config.py | Novos campos: `texts_file`, `max_audio_mb`, `max_take_seconds`; propriedade `sqlite_path` a partir de `database_url`. |

JSON nas colunas de métricas permite acrescentar campos (feedback da 008, momentos da 007) sem migração de esquema na V1.

## API

| Item | Arquivo | Responsabilidade |
| --- | --- | --- |
| `Container` + `build_container(settings)` + `get_container` | dependencies.py | Raiz de composição. O contêiner real é criado na primeira requisição que o usa, não em `create_app`, para o import do app e `/health` não criarem pastas nem banco. |
| `create_app(settings, container=None)` | app.py | Aceita um contêiner pronto, que é como os testes injetam fakes. |
| Schemas | schemas/sessions.py, texts.py | `SessionResponse` e sub-schemas, `SecondSampleIn` (com limites 0 a 1), `PracticeTextResponse`; conversão do domínio para o schema em funções do módulo. |
| `ler_audio_enviado` | audio_upload.py | Valida o tipo `audio/*` (RF-10), lê com teto de tamanho (RF-12) e traduz o tipo em extensão. |
| `interpretar_corpo` | schemas/sessions.py | `TypeAdapter(list[SecondSampleIn])` sobre o JSON do campo `corpo`; falha vira `InvalidBodySamples`. |
| Rotas | routes/sessions.py, texts.py | `POST /sessions` (201), `GET /sessions/{id}`, `GET /textos`. Funções **síncronas**, para o FastAPI rodá-las em threads e a transcrição não travar o servidor. |
| Mapeamento de erros | error_handlers.py | Registra em `STATUS_POR_ERRO`: `NoSpeechDetected` 422, `InvalidAudio` 415, `PracticeTextNotFound` 404, `SessionNotFound` 404, `InvalidValue` 422, `InvalidBodySamples` 422, `TakeTooLong` 422, `AudioTooLarge` 413. Também converte `RequestValidationError` do FastAPI para `{"erro": ...}`. |

Resposta de `POST /sessions` e `GET /sessions/{id}` (campos em português, planos): `id`, `criada_em`, `texto_id`, `duracao_s`, `ritmo_ppm`, `faixa_ritmo`, `vicios` (`termo`, `quantidade`), `total_vicios`, `pausas_longas`, `palavras_pouco_claras`, `clareza`, `wer`, `trocas`, `omissoes`, `insercoes` (os quatro últimos `null` sem referência) e `amostras_corporais`.

## Decisões de design

- **Tradução dos tipos de áudio:** `audio/webm → .webm`, `audio/ogg → .ogg`, `audio/wav`/`audio/x-wav → .wav`, `audio/mpeg → .mp3`, `audio/mp4 → .m4a`; outro `audio/*` vira `.bin`. O PyAV identifica pelo conteúdo, não pela extensão.
- **`SecondSample` validado duas vezes:** o schema de entrada recusa valores fora de 0 a 1 na borda; o value object recusa de novo (defesa do domínio). O campo extra `semRosto` da 006 é ignorado até a 006 decidir o contrato.
- **Catálogo inicial:** três textos curtos em português em `backend/textos/textos.json`, que você edita à vontade.
- **Sessão não guarda a transcrição.** A 008 vai precisar dela; o JSON em colunas permite acrescentar sem migração.

## Dependências novas

Nenhuma. `sqlite3` e `uuid` são da biblioteca padrão; `python-multipart` e `httpx` já estão no `pyproject.toml`.

## Arquivos

Criados em `backend/src/speakwise/`: os listados nas tabelas acima. Em `backend/`: `textos/textos.json`. Testes: `tests/unit/domain/test_second_sample.py`, `test_practice_session.py`, `test_take_limits.py`; `tests/unit/application/test_analyze_take.py`, `test_get_session.py`, `test_list_practice_texts.py`; `tests/integration/test_sqlite_session_repository.py`, `test_local_audio_storage.py`, `test_json_text_catalog.py`, `test_system_adapters.py`; `tests/e2e/test_sessions_api.py`, `test_texts_api.py`, `test_sessions_flow.py`; fakes em `tests/fakes.py`.

Alterados: `domain/errors.py`, `api/app.py`, `api/error_handlers.py`, `infrastructure/config.py`, `.env.example`, `CLAUDE.md` (árvore de pastas e portas).

## Estratégia de testes

- **Unitários** (domínio e aplicação) com fakes escritos à mão: `InMemorySessionRepository`, `InMemoryAudioStorage` (registra salvar e remover), `InMemoryTextCatalog`, `FixedClock`, `SequentialIdGenerator`, `FakeTranscriber`.
- **Integração:** SQLite em arquivo temporário (ida e volta com e sem comparação e corpo), `LocalAudioStorage` em `tmp_path` (nome gerado, extensão sanitizada, `remover` fora da pasta ignorado), catálogo lendo um JSON temporário e o `textos.json` real.
- **E2E** com `TestClient`: rotas com contêiner de fakes; um fluxo completo (POST e depois GET) com SQLite e armazenamento reais em `tmp_path` e `FakeTranscriber`. O Whisper real não entra aqui; ele já é coberto na 003.

## Riscos

| Risco | Mitigação |
| --- | --- |
| Transcrição síncrona demorar (take de 5 min) | Rota síncrona em thread, limite de duração, e a decisão da spec de resposta síncrona; processamento em segundo plano fica para depois. |
| Campos novos nas sessões (007, 008) | Métricas em JSON nas colunas; mapeador com padrões para campos ausentes. |
| Banco e áudio em caminhos relativos | Valem a partir de `backend/`, de onde o `uvicorn` roda (CLAUDE.md); `.env.example` já ajustado na 000. |
| Upload de vídeo | Rejeitado por tipo (`audio/*`) e nunca lido inteiro quando passa do teto. |
| Duas requisições simultâneas ao Whisper | Lock no transcritor (003). |
