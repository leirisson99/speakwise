# Implementação — 004-analisar-take

Diário de 2026-12-15.

## T1 — `SecondSample` (CA-07 no domínio)

- Testes: `tests/unit/domain/test_second_sample.py` (cada uma das seis proporções rejeita < 0 e > 1, aceita 0 e 1, segundo negativo, imutabilidade).
- Vermelho: `ModuleNotFoundError: ...second_sample`. Verde: dataclass congelada que valida os campos num laço sobre `fields(self)`.

## T2 — `TakeLimits` e `PracticeSession`

- Testes: `test_take_limits.py` (padrão 300 s, rejeita limite não positivo) e `test_practice_session.py` (duração negativa, data sem fuso, imutabilidade).
- Vermelho: `ModuleNotFoundError` nos dois módulos. Verde: `TakeLimits` e `PracticeSession`.
- Apoio: `amostra(...)` e `sessao(...)` em `tests/builders.py`.
- Extra além do plano: `PracticeSession` rejeita `criada_em` sem fuso horário, para a serialização ISO ser sempre inequívoca.

## T3 — `AnalyzeTake` com referência

- Testes: `tests/unit/application/test_analyze_take.py` (sessão salva com métricas de fala e clareza; transcreve o arquivo que o armazenamento guardou).
- Vermelho: `ModuleNotFoundError: speakwise.application.dto.analyze_take`.
- Verde: portas `AudioStorage`, `SessionRepository`, `TextCatalog`, `Clock`, `IdGenerator`; DTO `AnalyzeTakeInput`; `AnalyzeTakePorts`, `AnalyzeTakeRules` e `AnalyzeTake`; erro `PracticeTextNotFound` (antecipado, mas ainda não lançado). Fakes em `tests/fakes.py`: `InMemorySessionRepository`, `InMemoryAudioStorage`, `InMemoryTextCatalog`, `FixedClock`, `SequentialIdGenerator`.
- Deixado de propósito para as próximas tarefas: texto inexistente ainda não dá erro (T5), falha de transcrição ainda não remove o áudio (T6) e o limite de duração ainda não existe (T7).
- Correção durante o ciclo: o teste usava um atributo inventado (`caminho_audio_como_path`); trocado por `Path(sessao.caminho_audio)` antes de implementar.

## T4 — Sem texto de referência

- Teste: `test_sem_texto_a_sessao_nao_tem_comparacao`.
- **Sem vermelho:** passou de primeira, porque a T3 já tratava `texto_id` ausente. Teste de caracterização que trava o CA-02.

## T5 — Texto inexistente

- Testes: `test_texto_inexistente_lanca_erro` e `test_texto_inexistente_nao_salva_audio_nem_sessao` (nenhum arquivo salvo ou removido, nenhuma sessão, transcritor não chamado).
- Vermelho: 2 falhas (o caso de uso seguia sem texto, salvava o áudio e a sessão).
- Verde: `_texto_de_referencia` lança `PracticeTextNotFound` antes de qualquer efeito.

## T6 — Falha de transcrição

- Testes: `NoSpeechDetected` e `InvalidAudio` do transcritor não persistem a sessão e removem o áudio já salvo (arquivo some do armazenamento, uma remoção registrada).
- Vermelho: 2 falhas (o áudio ficava no armazenamento). Verde: `_transcrever` captura `SpeakwiseError` (exceção de domínio, não `Exception`), remove o áudio e relança.
- Decisão: `remover` entrou na porta `AudioStorage` desde a T3, como previsto no plano.

## T7 — Take longo demais (RF-11, CA-11)

- Testes: take de 300,1 s com limite de 300 s lança `TakeTooLong`, não persiste e remove o áudio; take de exatamente 300 s é aceito.
- Vermelho: 1 falha (o take longo era aceito); o teste do limite exato já passava. Verde: a checagem entrou em `_transcrever`, dentro do mesmo `try`, para reaproveitar a remoção do áudio.
- `TakeTooLong` criado em `domain/errors.py`.

## T8 — `GetSession` e `ListPracticeTexts`

- Testes: sessão salva é devolvida, id inexistente lança `SessionNotFound`, lista do catálogo (cheia e vazia).
- Vermelho: `ModuleNotFoundError` nos dois casos de uso. Verde: `GetSession`, `ListPracticeTexts`, `SessionNotFound`.
- Marco: camada de aplicação concluída; cobertura de `application/` conferida abaixo.

## T9 — Repositório SQLite (CA-05)

- Testes (`tests/integration/`): ida e volta com comparação e corpo (todas as listas e o enum `FaixaRitmo`), ida e volta sem comparação nem corpo, id inexistente devolve `None`, cria pasta e tabela ao construir, reabrir o repositório mantém as sessões, salvar o mesmo id substitui. Em `test_settings.py`: `sqlite_path` relativo, absoluto e rejeição de outro banco.
- Vermelho: `ModuleNotFoundError: ...sqlite_session_repository`.
- Verde: `SqliteSessionRepository` (`sqlite3` da biblioteca padrão, uma conexão por operação, tabela `sessions` com índice em `criada_em`), `SessionRecordMapper` (colunas simples e JSON para métricas) e `Settings.sqlite_path`.
- Refatoração: `_json` do mapper simplificado (recebe o dicionário pronto), com os testes verdes.
- Correção durante o ciclo: o teste retornava `object` com `type: ignore`; passou a retornar `PracticeSession`.

## T10 — Armazenamento de áudio (RF-06)

- Testes (`tests/integration/test_local_audio_storage.py`): nome gerado e distinto a cada gravação, extensão sanitizada (`.WEBM` vira `.webm`; `../../etc/passwd`, `webm`, `.` e vazio viram `.bin`), cria a pasta, remover apaga, remover inexistente não falha, remover fora da pasta é ignorado.
- Vermelho: `ModuleNotFoundError: ...local_audio_storage`. Verde: `LocalAudioStorage` com `uuid4().hex` e validação da extensão por regex.
- Extras além do plano: pasta criada se não existir e remoção de arquivo inexistente.

## T11 — Catálogo de textos (RF-07, CA-10)

- Testes (`tests/integration/test_json_text_catalog.py`): lista os textos do arquivo, busca por id, id inexistente devolve `None`, e o `textos.json` versionado tem 3 ou mais textos, ids únicos e conteúdo não vazio.
- Vermelho: `ModuleNotFoundError: speakwise.infrastructure.catalog`. Verde: `JsonTextCatalog` (lê o arquivo na construção) e `backend/textos/textos.json` com três textos em português escritos por mim; edite à vontade.
- Pasta nova `infrastructure/catalog/` (fora da árvore do CLAUDE.md; a árvore é atualizada no fechamento).

## T12 — Relógio e gerador de ids

- Testes (`tests/integration/test_system_adapters.py`): o relógio devolve hora UTC com fuso e próxima de agora; 100 ids são únicos e todos UUID versão 4.
- Vermelho: `ModuleNotFoundError: speakwise.infrastructure.clock`. Verde: `SystemClock` e `UuidIdGenerator`.

## T13 — Contêiner e `GET /textos` (RF-08, CA-10)

- Testes (`tests/e2e/test_texts_api.py`): a rota lista os textos do catálogo; `/health` não cria banco nem pastas; o contêiner real (SQLite e áudio em `tmp_path`, `textos.json` versionado) serve os 3 textos. Dublês agrupados em `Dobles` no `tests/e2e/conftest.py`.
- Vermelho: `ModuleNotFoundError: speakwise.api.dependencies` (o `conftest` não carregava).
- Verde: `api/dependencies.py` (`Container`, `build_container`, `get_container` com montagem preguiçosa e trava), `api/schemas/texts.py`, `api/routes/texts.py`, `create_app(settings, container=None)`.
- `Settings` ganhou `texts_file` e `max_take_seconds`; `.env.example` atualizado junto (o teste que compara os padrões com o exemplo continua verde). `max_audio_mb` entra na T17.
- `FakeTranscriber` passou a expor `transcricao` e `erro` como atributos públicos, para os testes de API trocarem o comportamento.

## T14 — `POST /sessions` (RF-08, CA-06)

- Testes (`tests/e2e/test_sessions_api.py`): envio válido devolve 201 com id, texto, duração, ritmo, vícios, clareza e WER; sem texto a comparação vem nula; o áudio chega ao armazenamento com a extensão `.webm`.
- Vermelho: 3 falhas (a rota não existia). Verde: `api/schemas/sessions.py` (`SessionResponse` e sub-schemas, `para_resposta`), `api/audio_upload.py` (`extensao_do_tipo`), `api/routes/sessions.py` (função síncrona, comentário explica o porquê).
- Ainda não feito de propósito: corpo corporal (T15), validação de tipo (T16), tamanho (T17), mapeamento de erros (T19).

## T15 — Amostras corporais (CA-07)

- Testes: corpo válido é guardado e devolvido; proporção fora de 0 a 1 (quatro campos) devolve 422 com `erro`; JSON malformado, `{}`, objeto incompleto e segundo negativo devolvem 422 sem salvar áudio nem sessão; campos extras (`semRosto`) são ignorados; corpo vazio equivale a sem corpo.
- Vermelho: 9 falhas. Verde: `SecondSampleIn` (limites 0 a 1), `interpretar_corpo` (traduz `ValidationError` do Pydantic em `InvalidBodySamples`) e `InvalidBodySamples` mapeado para 422 em `STATUS_POR_ERRO`.
- Refatoração: a rota ficou com 4 parâmetros (limite do CLAUDE.md: 3). Os campos do formulário foram agrupados em `EnvioDeTake`/`receber_envio` (`api/audio_upload.py`), e a rota ficou com 2.
- O mapeamento dos demais erros continua na T19.

## T16 — Só áudio (RF-10, CA-08)

- Testes: `video/webm`, `video/mp4`, `text/plain`, `application/octet-stream` e tipo vazio devolvem 415 sem salvar nada; `audio/webm;codecs=opus` é aceito.
- Vermelho: 5 falhas. Verde: `receber_envio` lança `InvalidAudio` quando o tipo não começa com `audio/`; `InvalidAudio` mapeado para 415.

## T17 — Tamanho máximo do upload (RF-12, CA-12)

- Testes: upload de 11 bytes com limite de 10 devolve 413 sem gravar nada; 10 bytes é aceito; `Settings.max_audio_mb` tem padrão 25.
- Vermelho: 3 falhas e 21 erros de coleta (o `Container` ainda não tinha `max_audio_bytes`). Verde: `Settings.max_audio_mb` (e `MAX_AUDIO_MB` no `.env.example`), `Container.max_audio_bytes`, `ler_audio` (lê no máximo `limite + 1` bytes) e `AudioTooLarge` mapeado para 413.
- Limitação conhecida: o Starlette já recebeu o corpo multipart (em arquivo temporário) antes da rota rodar; o teto impede carregar o áudio na memória e persistir sessão, mas não evita o recebimento em si. Aceitável para uso local.

## T18 — `GET /sessions/{id}` (CA-09)

- Testes: o GET devolve exatamente o corpo do POST; id inexistente devolve 404 com `{"erro": "Sessão não encontrada."}`.
- Vermelho: 2 falhas (rota inexistente). Verde: rota `obter_sessao`; `SessionNotFound` mapeado para 404.

## T19 — Mapeamento de erros (RF-09)

- Testes (`tests/e2e/test_error_mapping.py`): `NoSpeechDetected` 422, `InvalidAudio` 415, `InvalidValue` 422 (vindos do transcritor falso), texto inexistente 404, take acima do limite 422 sem deixar áudio nem sessão, e parte obrigatória ausente 422 com corpo `{"erro": "Requisição inválida: audio."}` (sem CA novo).
- Vermelho: 5 falhas; `InvalidAudio` já estava mapeado desde a T16.
- Verde: `STATUS_POR_ERRO` completo (`NoSpeechDetected`, `PracticeTextNotFound`, `TakeTooLong`, `InvalidValue`, além dos já registrados) e `tratar_requisicao_invalida` para o `RequestValidationError` do FastAPI.
- Refatoração: o teste parametrizado ficou com 4 parâmetros; agrupei erro e status numa tupla.

## T20 — Fluxo completo (CA-05 e CA-06 integrados)

- Testes (`tests/e2e/test_sessions_flow.py`, SQLite e pasta de áudio reais em `tmp_path`, transcritor falso): POST e GET devolvem o mesmo corpo e o áudio fica gravado em disco; a sessão sobrevive a um novo app com o mesmo banco; falha de transcrição não deixa áudio nem sessão.
- Vermelho: `TypeError: build_container() got an unexpected keyword argument 'transcriber'`. Verde: `build_container(settings, transcriber=None)` (para trocar só o Whisper nos testes de ponta a ponta, sem duplicar a composição).
- Correção durante o ciclo: a frase de teste "me chamo assim né" contava dois vícios ("assim" também está na lista); o teste foi ajustado, o código não.

## T21 — Fechamento

- Resultado: 211 testes passando e 2 pulados (os de fala da 003, sem `fala_curta.webm`); `ruff check`, `ruff format --check` e `mypy --strict` limpos.
- Cobertura: 100% do pacote (domain e application incluídos). Houve um `raise` inalcançável no serializador do mapper (`session_record_mapper.py`); foi simplificado.
- Camadas por grep: `domain` só importa do próprio `domain`; `application` não importa `infrastructure` nem `api`; sem `print` nem `except Exception`. O teste `test_architecture.py` segue verde.
- `CLAUDE.md`: árvore atualizada (`catalog/`, `clock.py`, `ids.py`, `audio_upload.py`, portas `Clock` e `IdGenerator`) e comando `pytest -m "not whisper"`. `.env.example` já tem `TEXTS_FILE`, `MAX_TAKE_SECONDS` e `MAX_AUDIO_MB`.
- **Não verificado:** subir o `uvicorn` de verdade e enviar um áudio pelo Whisper real. A tentativa foi negada pelas permissões (o comando continha `rm -rf`) e não foi refeita por outro caminho. Os testes de ponta a ponta cobrem a API com SQLite e disco reais, e a 003 cobre o Whisper real em silêncio; falta a junção com fala real.
- Não executado: o subagente `architecture-reviewer`.
