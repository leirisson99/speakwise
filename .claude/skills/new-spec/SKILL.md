---
name: new-spec
description: Cria a pasta specs/NNN-nome com os 5 arquivos do fluxo SDD (spec, plan, tasks, implementation, approval) e propõe a spec.md. Use quando o usuário pedir uma nova spec ou funcionalidade.
---

# Nova spec (SDD)

1. Descubra o próximo número livre em `specs/` (3 dígitos) e use um nome curto em kebab-case.
2. Crie `specs/NNN-nome/` com os 5 arquivos. Parta dos modelos em `docs/_model/` se tiverem conteúdo; senão use a estrutura do CLAUDE.md.
3. Preencha **apenas** `spec.md`: contexto, requisitos `RF-01...`, critérios de aceite em Dado / Quando / Então (`CA-01...`), fora de escopo.
4. `plan.md`, `tasks.md` e `implementation.md` ficam com o cabeçalho e a nota "aguardando portão anterior".
5. `approval.md` segue o modelo do CLAUDE.md com os três portões em `pendente`.
6. Pare e peça a aprovação do portão 1. Nunca marque um portão como aprovado sozinho.
