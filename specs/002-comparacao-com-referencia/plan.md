# Plano — 002-comparacao-com-referencia

Base: spec aprovada em 2026-12-15. Domínio puro. **Depende da 001** (`Word`, `InvalidValue`, `normalizar_texto`, `tests/builders.py`), então vem depois dela.

## Visão geral

```
ReferenceComparator ──► normalizar_texto (001)
        │  └──────────► jiwer.process_words
        ▼
ReferenceComparison ◄── Troca, Omissao, Insercao
```

## Classes e value objects (`domain/`)

| Item | Arquivo | Responsabilidade |
| --- | --- | --- |
| `PracticeText` | `entities/practice_text.py` | `id`, `titulo`, `conteudo`. Dataclass congelada: o catálogo é somente leitura. |
| `Troca` | `value_objects/reference_comparison.py` | `posicao`, `esperada`, `falada`. |
| `Omissao` | idem | `posicao`, `esperada`. |
| `Insercao` | idem | `posicao`, `falada`. |
| `ReferenceComparison` | idem | `wer`, `clareza`, `trocas`, `omissoes`, `insercoes` (tuplas). Valida `wer >= 0` e `clareza` entre 0 e 1. |
| `EmptyReference(SpeakwiseError)` | `errors.py` | Referência sem nenhuma palavra após normalizar. |
| `ReferenceComparator` | `services/reference_comparator.py` | `comparar(referencia: str, palavras: Sequence[Word]) -> ReferenceComparison`. |

## Decisões de design

- **`posicao`** é o índice (a partir de 0) da palavra na referência normalizada. Para inserção, é o índice da palavra da referência que vem logo depois do trecho inserido. O frontend soma 1 se quiser exibir.
- **As palavras `esperada` e `falada` aparecem normalizadas** (minúsculas, sem pontuação), porque é nelas que a comparação acontece.
- **Pipeline:** normalizar a referência e cada `Word.texto`, separar em tokens, entregar ao `jiwer.process_words` e traduzir os blocos do alinhamento (`substitute`, `delete`, `insert`; `equal` é ignorado). Um `Word` que vira vazio após normalizar (por exemplo "...") some; um que vira vários tokens (por exemplo "guarda-chuva") conta como vários, igual na referência.
- **`jiwer` dentro do `domain/`:** o CLAUDE.md diz que o domínio "não importa nada de fora dele" e, ao mesmo tempo, lista `jiwer` e `ReferenceComparator` no domínio. Interpreto a regra como "nenhuma camada externa nem I/O"; `jiwer` é cálculo puro sobre strings. O teste de arquitetura só veda importar camadas do projeto, então não acusa. A alternativa (alinhamento próprio de ~30 linhas, sem `jiwer`) fica descartada por duplicar o que a spec manda usar. **Peço sua confirmação deste ponto na aprovação do plano.**
- **Clareza:** `max(0, min(1, 1 - wer))`; `wer` fica sem limite superior (pode passar de 1 com muitas inserções).
- **Nome da exceção:** a spec diz `ReferenciaVazia`; uso `EmptyReference` para seguir `NoSpeechDetected` e `PracticeTextNotFound` (exceções em inglês). Se preferir o nome da spec, é só trocar.
- **Casos de borda sem CA novo:** nenhuma palavra falada dá `wer = 1`, tudo em `omissoes`, `clareza = 0`.

## Arquivos

Criados em `backend/src/speakwise/domain/`: `entities/practice_text.py`, `value_objects/reference_comparison.py`, `services/reference_comparator.py`; alterado `errors.py`.

Testes em `backend/tests/unit/domain/`: `test_practice_text.py`, `test_reference_comparison.py`, `test_reference_comparator.py`.

Alterado: `specs/002-comparacao-com-referencia/implementation.md`.

## Dependências novas

Nenhuma: `jiwer` (4.0.0, tipado) já está no `pyproject.toml`.

## Estratégia de testes

Unitários, sem fakes. `jiwer` roda de verdade porque é cálculo puro, rápido e sem I/O. Os testes usam o `tests/builders.py` da 001 e frases curtas e legíveis, como "eu gosto de café quente hoje".

## Riscos

| Risco | Mitigação |
| --- | --- |
| `jiwer` mudar o formato do alinhamento | Versão fixa no `uv.lock`; a tradução dos blocos fica num método privado coberto por CA-02, CA-03 e CA-04. |
| Acento e número por extenso inflarem o WER | Decisão da spec (manter acentos, não normalizar números); documentada nos testes. |
| `jiwer` no domínio ferir a regra do CLAUDE.md | Pergunta explícita no portão 2 (acima). |
