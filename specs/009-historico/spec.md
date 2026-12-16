# 009 — Histórico

## Contexto

Listar as sessões passadas com os números principais, para o frontend desenhar os gráficos de evolução. O cálculo e a ordenação ficam no backend; o frontend só exibe.

## Requisitos

- **RF-01** Caso de uso `ListSessions` com filtros opcionais por `texto_id` e por período, paginação `limite` (padrão 30, máximo 100) e `deslocamento`.
- **RF-02** Ordem: mais recente primeiro.
- **RF-03** `SessionSummary` (DTO): `id`, `criada_em`, `texto_id`, `ritmo_ppm`, `total_vicios`, `clareza` (nulável), `contato_visual` (nulável), `total_momentos`.
- **RF-04** Rota `GET /sessions` com `limite`, `deslocamento`, `texto_id`, `de`, `ate`; resposta com `itens` e `total`.
- **RF-05** `SessionRepository` ganha `listar(filtro) -> (sessões, total)`, implementado no SQLite com consulta paginada.
- **RF-06** `limite` fora do intervalo ou datas invertidas devolvem 422.

## Critérios de aceite

- **CA-01** Dadas 3 sessões em datas diferentes, quando listadas, então vêm da mais recente para a mais antiga.
- **CA-02** Dadas 5 sessões e `limite=2`, `deslocamento=2`, então devolve a 3ª e a 4ª, com `total == 5`.
- **CA-03** Dado filtro por `texto_id`, então só as sessões daquele texto.
- **CA-04** Dado filtro de período, então só as sessões dentro dele, inclusive nas bordas.
- **CA-05** Dada sessão sem referência, então `clareza` é `null`; sem corpo, `contato_visual` é `null`.
- **CA-06** Dado repositório vazio, então `itens == []` e `total == 0`.
- **CA-07** Dado `limite=101`, então 422.
- **CA-08** Dado `de` posterior a `ate`, então 422.
- **CA-09** Mesma consulta no SQLite temporário devolve o mesmo resultado que o repositório em memória (integração).

## Questões em aberto

1. Basta a lista resumida para os gráficos, ou prefere um endpoint de séries já agregadas por dia?

## Fora de escopo

Exclusão ou edição de sessões, comparação entre sessões, exportação.
