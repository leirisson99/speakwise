# Plano — 001-metricas-de-fala

Base: spec aprovada em 2026-12-15. Domínio puro, sem I/O e sem dependências novas. Depende só da 000 (`SpeakwiseError`).

## Visão geral

```
SpeechAnalyzer ──► SpeechConfig
      │  └───────► normalizar_texto
      ▼
 SpeechMetrics ◄── Pausa, VicioContado, FaixaRitmo, Word
```

## Classes e value objects (`domain/`)

| Item | Arquivo | Responsabilidade |
| --- | --- | --- |
| `InvalidValue(SpeakwiseError)` | `errors.py` | Valor que viola uma invariante de um value object. |
| `Word` | `value_objects/word.py` | `texto`, `inicio_s`, `fim_s`, `confianca`. Valida `fim >= inicio` e confiança entre 0 e 1. |
| `SpeechConfig` | `value_objects/speech_config.py` | Vícios, pausa longa (0,8 s), confiança mínima (0,5), faixa de ritmo (130 a 170 ppm). Valida valores positivos e `minimo <= maximo`. |
| `Pausa` | `value_objects/speech_metrics.py` | `inicio_s`, `fim_s`, `duracao_s`. |
| `VicioContado` | `value_objects/speech_metrics.py` | `termo`, `quantidade`. |
| `FaixaRitmo` (enum) | `value_objects/speech_metrics.py` | `ABAIXO`, `DENTRO`, `ACIMA`. |
| `SpeechMetrics` | `value_objects/speech_metrics.py` | `ritmo_ppm`, `faixa_ritmo`, `vicios`, `pausas_longas`, `palavras_pouco_claras`; propriedade `total_vicios`. |
| `normalizar_texto(texto)` | `services/normalization.py` | Minúsculas, pontuação vira espaço, espaços colapsados, forma Unicode NFC. Reutilizada pela 002. |
| `SpeechAnalyzer` | `services/speech_analyzer.py` | `analisar(palavras) -> SpeechMetrics`; recebe `SpeechConfig` no construtor. Um método privado por métrica. |

Todos os value objects são `@dataclass(frozen=True)`; coleções são `tuple`, nunca `list`, para a imutabilidade valer de verdade.

## Decisões de design

- **Nomes em português só no que é exposto** (`ritmo_ppm`, `vicios`, `pausas_longas`, `palavras_pouco_claras`, `inicio_s`); estrutura em inglês (`SpeechAnalyzer`, `Word`).
- **Vícios:** comparação por palavra isolada após `normalizar_texto`; o conjunto de vícios também é normalizado, então "Né" na config funciona. Ordem do resultado: quantidade decrescente, depois termo, para o teste e a API serem determinísticos. Vício que não apareceu não entra na lista.
- **Pausa longa:** intervalo = `inicio` da próxima palavra menos `fim` da atual. Compara-se com `round(intervalo, 3)` porque `1,8 - 1,0` em ponto flutuante pode dar 0,7999... e o limite de 0,8 s precisa ser exato (o Whisper entrega tempos em centésimos de segundo). Sobreposição de palavras (intervalo negativo) não é pausa.
- **Ritmo:** `quantidade de palavras / ((fim da última - início da primeira) / 60)`. Assume palavras em ordem cronológica, que é como o `Transcriber` as entrega.
- **Casos de borda sem CA novo, derivados do RF-03:** duração total zero (uma palavra de duração zero) dá `ritmo_ppm = 0` e `faixa_ritmo = None`, em vez de dividir por zero. Sem palavras, o mesmo (CA-06).
- **Palavra pouco clara:** confiança estritamente menor que o mínimo; guarda a própria `Word` (texto, tempos e confiança), que já carrega "o tempo de cada uma".
- **Lista de vícios padrão** (spec): `né, tipo, então, assim, hum, ah, éh, sabe, entendeu, basicamente`, definida como constante no módulo de `SpeechConfig`.

## Arquivos

Criados em `backend/src/speakwise/domain/`: `errors.py` (alterado, vem da 000), `value_objects/word.py`, `value_objects/speech_config.py`, `value_objects/speech_metrics.py`, `services/normalization.py`, `services/speech_analyzer.py`.

Testes em `backend/tests/unit/domain/`: `test_word.py`, `test_normalization.py`, `test_speech_config.py`, `test_speech_metrics.py`, `test_speech_analyzer.py`; helper `backend/tests/builders.py` (`palavra(...)`, `palavras_em_sequencia(...)`), reaproveitado pela 002.

Alterado: `specs/001-metricas-de-fala/implementation.md`.

## Dependências novas

Nenhuma.

## Estratégia de testes

Somente unitários, sem fakes (domínio puro). Um comportamento por teste, no padrão Arrange / Act / Assert. Nomes descrevem o comportamento, por exemplo `test_pausa_de_0_8_segundos_e_longa` e `test_pausa_de_0_79_segundos_nao_e_longa`. O helper `palavras_em_sequencia` monta palavras de 0,5 s sem intervalo, o que torna CA-01 exato (120 palavras, 60,0 s).

## Riscos

| Risco | Mitigação |
| --- | --- |
| Imprecisão de ponto flutuante nos limites (0,8 s e 0,5) | Arredondar o intervalo a milissegundos; testes nos dois lados do limite (CA-04, CA-05). |
| "então" e "assim" inflam os vícios | Aceito na spec; a lista é configurável por `SpeechConfig` (CA-08). |
| Mudar limites sem atualizar a spec | Padrões vivem só em `SpeechConfig` e são cobertos por teste (regra 6 do CLAUDE.md). |
