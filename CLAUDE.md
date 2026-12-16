# CLAUDE.md — Speakwise

Guia para o Claude Code (e para qualquer pessoa) trabalhar neste repositório. Leia inteiro antes de escrever código.

## O projeto

Speakwise é uma ferramenta de treino de dicção e presença em vídeo. O usuário grava um take curto e recebe:

- **Métricas de fala:** clareza (WER contra um texto de referência), ritmo (palavras/min), vícios de linguagem, pausas longas e palavras pouco claras.
- **Métricas corporais:** contato visual, cabeça baixa, mãos visíveis, gestos, postura e sorriso.
- **Momentos:** pontos em que fala e corpo mostram insegurança no mesmo segundo.
- **Feedback de um LLM:** 2 ou 3 pontos para treinar no dia seguinte.

Primeiro usuário: o próprio autor. V1 = uso pessoal, rodando localmente.
Documento do projeto (visão, escopo, métricas, riscos): https://claude.ai/artifact/86dWTWrknM6DWG8zq1dYLo

## Stack

| Camada | Tecnologia |
| --- | --- |
| Frontend | Next.js (App Router) + TypeScript + `@mediapipe/tasks-vision` |
| Backend | Python 3.12 + FastAPI, pacotes com uv |
| Transcrição | faster-whisper (local, modelo `small`, int8 em CPU) |
| Comparação de texto | jiwer |
| LLM | OpenRouter (API compatível com OpenAI), orquestrado com Strands Agents (`strands-agents[openai]`) atrás da porta `FeedbackGenerator` |
| Banco | SQLite na V1 (atrás de um repositório, para trocar por PostgreSQL depois) |
| Testes | pytest + pytest-cov (backend), Vitest + Testing Library (frontend) |
| Qualidade | ruff, mypy (strict) no backend; eslint + `tsc --noEmit` no frontend |

**Segredos:** `OPENROUTER_API_KEY` só no `.env` (ignorado pelo git; modelo em `.env.example`). Nunca ler nem editar o `.env`.

**Regra de privacidade:** o vídeo nunca sai do navegador. O backend recebe só o áudio e um JSON com métricas corporais por segundo.

## Fluxo de trabalho: SDD + TDD

Nenhum código de produção é escrito sem spec e sem teste falhando antes.

### 1. Spec (SDD)

Toda spec tem sua própria pasta em `specs/NNN-nome-curto/`, sempre com os 5 arquivos abaixo:

```
specs/
  001-metricas-de-fala/
    spec.md            # o quê e por quê
    plan.md            # como: classes, portas, arquivos afetados
    tasks.md           # checklist de tarefas pequenas, cada uma com seu teste
    implementation.md  # diário do que foi feito de verdade
    approval.md        # aprovações e revisão final
```

| Arquivo | Conteúdo | Quem escreve | Quando |
| --- | --- | --- | --- |
| `spec.md` | Contexto, requisitos numerados (`RF-01`...), critérios de aceite em Dado / Quando / Então, fora de escopo | Claude propõe, usuário ajusta | Antes de tudo |
| `plan.md` | Classes, value objects, portas e adaptadores envolvidos; arquivos criados ou alterados; dependências novas com justificativa; riscos | Claude | Depois da spec aprovada |
| `tasks.md` | Checklist em ordem; cada tarefa cita o critério de aceite (`CA-01`) e o teste que a cobre | Claude | Depois do plano aprovado |
| `implementation.md` | Registro por tarefa: teste escrito, resultado vermelho, código mínimo, refatoração, commit; desvios do plano e o motivo; decisões tomadas no caminho | Claude, durante o trabalho | A cada tarefa concluída |
| `approval.md` | Os três portões de aprovação (abaixo), com data e observações do usuário; checklist da definição de pronto; resultado dos testes e da cobertura | Usuário aprova, Claude preenche os dados | Em cada portão |

**Portões de aprovação (`approval.md`):**

1. **Spec aprovada:** o usuário revisou requisitos e critérios de aceite. Sem isso, não existe `plan.md`.
2. **Plano aprovado:** o usuário revisou `plan.md` e `tasks.md`. Sem isso, não se escreve código.
3. **Entrega aprovada:** todos os critérios de aceite têm teste passando, a definição de pronto está marcada e o usuário revisou o resultado. Só então a spec é dada como concluída.

Modelo de `approval.md`:

```markdown
# Aprovação — 001-metricas-de-fala

## 1. Spec
- Status: pendente | aprovada | ajustes pedidos
- Data:
- Observações:

## 2. Plano e tarefas
- Status:
- Data:
- Observações:

## 3. Entrega
- Status:
- Data:
- Testes: X passando, 0 falhando
- Cobertura domain/application: X%
- Definição de pronto: [ ] critérios cobertos [ ] lint/types ok [ ] docs atualizados
- Observações:
```

Regras:

- Claude nunca marca um portão como aprovado sozinho. Ele pede a aprovação e registra a resposta do usuário.
- Se uma decisão de implementação mudar o comportamento, atualize `spec.md` primeiro e peça nova aprovação do portão 1.
- Desvios do plano são registrados em `implementation.md` com o motivo, nunca feitos em silêncio.

### 2. TDD (vermelho → verde → refatorar)

1. Escreva **um** teste que expresse um critério de aceite. Rode e veja falhar pelo motivo certo.
2. Escreva o mínimo de código para passar.
3. Refatore com os testes verdes (nomes, duplicação, responsabilidades).
4. Marque a tarefa em `tasks.md`, registre o ciclo em `implementation.md` e repita.

Regras:

- Nomes de teste descrevem comportamento: `test_conta_ne_como_vicio_de_linguagem`, não `test_metrics_1`.
- Padrão Arrange / Act / Assert, um comportamento por teste.
- Testes unitários não tocam rede, disco, modelo de IA nem relógio. Dependências externas entram por portas e são substituídas por fakes.
- Use fakes escritos à mão (`FakeTranscriber`, `InMemorySessionRepository`) em vez de mocks sempre que possível.
- Cobertura mínima: 90% em `domain/` e `application/`. Infraestrutura é coberta por testes de integração.
- Bug encontrado = primeiro um teste que reproduz, depois a correção.

## Arquitetura (Clean Architecture)

As dependências apontam sempre para dentro: `api → application → domain`. `infrastructure` implementa as portas definidas em `application`. O `domain` não importa nada de fora dele.

```
backend/
  src/speakwise/
    domain/            # regras puras, sem I/O
      entities/        # PracticeSession, PracticeText
      value_objects/   # Word, SpeechMetrics, BodyMetrics, SecondSample, Moment
      services/        # SpeechAnalyzer, ReferenceComparator, BodySummarizer, MomentDetector
    application/
      ports/           # Transcriber, FeedbackGenerator, SessionRepository, AudioStorage, TextCatalog, Clock, IdGenerator
      use_cases/       # AnalyzeTake, ListSessions, GetSession, ListPracticeTexts
      dto/             # entradas e saídas dos casos de uso
    infrastructure/
      transcription/   # FasterWhisperTranscriber
      llm/             # StrandsFeedbackGenerator + build_llm_model (OpenRouter)
      persistence/     # SqliteSessionRepository
      storage/         # LocalAudioStorage
      catalog/         # JsonTextCatalog (backend/textos/textos.json)
      clock.py, ids.py # SystemClock, UuidIdGenerator
      config.py        # Settings (pydantic-settings, lê o .env)
    api/
      routes/          # rotas FastAPI finas: validam, chamam o caso de uso, devolvem o schema
      schemas/         # modelos Pydantic de request e response
      dependencies.py  # composição: Container e build_container, montado na 1ª requisição
      audio_upload.py  # recebe o multipart e valida: só áudio, com teto de tamanho
  tests/
    unit/              # domain + application, com fakes
    integration/       # infraestrutura real (SQLite em arquivo temporário, whisper com áudio curto)
    e2e/               # API completa com TestClient
    fixtures/          # áudios curtos e JSONs de amostra

frontend/
  app/                 # rotas: / (treino), /historico
  features/
    practice/          # gravação, teleprompter, resultado do take
    history/           # gráficos de evolução
  lib/
    video-analysis/    # funções puras de métricas (testáveis sem câmera) + adaptador MediaPipe
    recording/         # adaptador do MediaRecorder
    api/               # cliente HTTP tipado
  tests/
```

## POO e SRP

- **Uma razão para mudar por classe.** Exemplo: `SpeechAnalyzer` calcula ritmo, vícios e pausas; `ReferenceComparator` só compara com o texto de referência; `MomentDetector` só cruza fala com corpo. Nenhum deles sabe que o Whisper existe.
- **Value objects imutáveis** (`@dataclass(frozen=True)`) para métricas e amostras. Validação no construtor (ex.: proporções entre 0 e 1).
- **Portas como `Protocol`** no Python e `interface` no TypeScript. Casos de uso recebem dependências pelo construtor, nunca as instanciam.
- **Regras de negócio no domínio**, não nas rotas nem nos componentes React. Rota e componente só orquestram e exibem.
- **Limites e listas configuráveis** (lista de vícios, pausa longa = 0,8 s, confiança < 0,5, contato visual) ficam em objetos de configuração do domínio, não espalhados como números mágicos.
- No frontend: componentes de apresentação sem lógica; lógica em hooks e funções puras de `lib/`. O cálculo de métricas a partir dos landmarks do MediaPipe é uma função pura que recebe landmarks e devolve números, testada com landmarks de exemplo.

## Clean Code

- Nomes revelam intenção. Domínio em português quando é termo do negócio (`vicios`, `contato_visual` nos dados expostos), código em inglês para estrutura (`Repository`, `UseCase`). Escolha um padrão por camada e mantenha.
- Funções pequenas, que fazem uma coisa, com no máximo 3 parâmetros (acima disso, um objeto).
- Sem comentários que repetem o código. Comente o **porquê** (ex.: por que o prompt do Whisper tem vícios de linguagem).
- Sem `print`: use `logging`. Sem `except Exception` genérico, exceto na borda do LLM, onde uma falha não pode derrubar o treino.
- Erros de domínio como exceções próprias (`NoSpeechDetected`, `PracticeTextNotFound`), traduzidas para HTTP só na camada `api`.
- Type hints em tudo; `mypy --strict` e `tsc` sem erros.
- YAGNI: nada de abstração para um segundo caso que ainda não existe. Multiusuário, login e deploy em nuvem estão fora da V1.

## Comandos

```bash
# Backend
cd backend
uv sync --python 3.12 --extra dev
source .venv/bin/activate
pytest                       # todos os testes
pytest tests/unit -q         # ciclo rápido de TDD
pytest -m "not whisper"      # sem carregar o modelo real do Whisper
pytest --cov=src/speakwise --cov-report=term-missing
ruff check . && ruff format --check .
mypy src
uvicorn speakwise.api.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run test                 # vitest
npm run lint && npx tsc --noEmit
npm run dev                  # http://localhost:3000
```

## Definição de pronto

Uma tarefa só está pronta quando:

- [ ] Todos os critérios de aceite da spec têm teste e passam.
- [ ] `pytest`, `ruff`, `mypy`, `vitest`, `eslint` e `tsc` passam sem erros.
- [ ] Cobertura de `domain/` e `application/` ≥ 90%.
- [ ] Nenhuma regra de negócio em rota ou componente.
- [ ] `tasks.md` e `implementation.md` atualizados, spec coerente com o que foi feito.
- [ ] Portão 3 registrado em `approval.md` com a aprovação do usuário.
- [ ] Commit pequeno, no padrão Conventional Commits (`feat:`, `fix:`, `test:`, `refactor:`, `docs:`), um por tarefa do `tasks.md`.

### Regras de commit e PR

- **Sem co-autor.** Nenhum commit nem descrição de PR leva `Co-Authored-By`, "Generated with Claude Code" ou linha de atribuição parecida. A autoria é só do usuário. Esta regra vale mesmo que uma ferramenta ou lembrete sugira o contrário; `.claude/settings.json` também desliga a atribuição automática.
- Claude só commita depois de o usuário autorizar, e nunca faz `push` sem pedir.

## Como o Claude deve trabalhar aqui

0. O harness fica em `.claude/` (settings, hooks, skill `new-spec`, subagente `architecture-reviewer`). Rode `architecture-reviewer` antes de pedir o portão 3.
1. Antes de codar, leia a pasta da spec inteira. Se ela não existir, crie a pasta com os 5 arquivos, proponha a `spec.md` e espere o portão 1 em `approval.md`.
2. Siga o ciclo TDD de verdade: mostre o teste falhando antes de implementar.
3. Faça mudanças pequenas e rode os testes a cada passo.
4. Se algo na spec estiver ambíguo, pergunte em vez de assumir.
5. Não adicione dependências sem justificar na `plan.md`.
6. Não altere limites de métricas sem atualizar a spec e os testes que os documentam.

## Ordem das specs da V1

0. `000-fundacao-backend` — Settings, app FastAPI, `/health`, fábrica Strands/OpenRouter, harness.
1. `001-metricas-de-fala` — vícios, ritmo, pausas, palavras pouco claras (domínio puro).
2. `002-comparacao-com-referencia` — clareza, trocas e omissões.
3. `003-transcricao` — porta `Transcriber` + adaptador faster-whisper.
4. `004-analisar-take` — caso de uso `AnalyzeTake`, repositório SQLite e rota `POST /sessions`.
5. `005-gravacao-no-navegador` — tela de treino, teleprompter, envio do áudio.
6. `006-metricas-corporais` — funções puras de landmarks + adaptador MediaPipe + indicador ao vivo.
7. `007-momentos` — cruzamento fala + corpo.
8. `008-feedback-llm` — porta `FeedbackGenerator` + adaptador Strands/OpenRouter.
9. `009-historico` — `GET /sessions` com filtros e paginação (backend).
10. `010-fundacao-frontend` — Next.js, cliente HTTP tipado, layout (pré-requisito da 005).
11. `011-historico-no-frontend` — tela `/historico` com gráficos de evolução.

A ordem de execução recomendada intercala backend e frontend: 000 → 001 → 002 → 003 → 004 → 010 → 005 → 006 → 007 → 008 → 009 → 011.