# 010 — Fundação do frontend

## Contexto

Base executável do frontend antes das telas: projeto Next.js (App Router) com TypeScript estrito, testes, lint, cliente HTTP tipado e layout com navegação. Equivale à 000 do backend e deve ser concluída antes da 005.

## Requisitos

- **RF-01** Projeto em `frontend/` com Next.js (App Router), TypeScript `strict`, ESLint, Vitest e Testing Library, nas pastas do CLAUDE.md (`app/`, `features/`, `lib/`, `tests/`).
- **RF-02** Scripts `npm run test`, `npm run lint` e `npx tsc --noEmit` funcionando e limpos.
- **RF-03** `lib/api/` com cliente HTTP tipado: base URL em `NEXT_PUBLIC_API_URL` (padrão `http://localhost:8000`), `ApiError` com `status` e a mensagem do campo `erro` das respostas do backend, e erro de rede distinto de erro HTTP.
- **RF-04** Layout raiz com navegação entre `/` (Treino) e `/historico`.
- **RF-05** Tipos TypeScript do contrato da API (`Sessao`, `SessionSummary`, `PracticeText`, `SecondSample`, `Feedback`, `Moment`) em `lib/api/types.ts`, espelhando as specs 004, 007, 008 e 009.
- **RF-06** `.env.example` do frontend e instrução de comandos no CLAUDE.md validada.

## Critérios de aceite

- **CA-01** Dado o projeto recém-criado, quando `npm run test`, `npm run lint` e `tsc --noEmit` rodam, então passam sem erro.
- **CA-02** Dada resposta 404 com `{"erro": "Sessão não encontrada"}`, quando o cliente a processa, então lança `ApiError` com `status 404` e essa mensagem.
- **CA-03** Dada falha de rede, então lança `NetworkError`, distinto de `ApiError`.
- **CA-04** Dada `NEXT_PUBLIC_API_URL` definida, então as chamadas usam essa base; sem ela, usam o padrão.
- **CA-05** Dado o layout renderizado, então há links para `/` e `/historico`.
- **CA-06** Dado `fetch` substituído por fake, então nenhum teste usa a rede.

## Decisões propostas

- Estilo: Tailwind CSS (justificar no plano). Sem biblioteca de componentes na V1.
- Cliente HTTP em cima de `fetch`, sem axios.
- Tipos escritos à mão na V1; geração a partir do OpenAPI do FastAPI fica para depois (YAGNI).
- **Dependência do backend:** o navegador em `localhost:3000` chama `localhost:8000`, então o backend precisa liberar CORS (origem configurável). Registrado como RF-07 da spec 000.

## Questões em aberto

1. Aceita Tailwind, ou prefere CSS Modules?
2. Gerenciador de pacotes do frontend: npm (como no CLAUDE.md) ou pnpm?

## Fora de escopo

Telas de treino e histórico (005, 011), autenticação, deploy, i18n.
