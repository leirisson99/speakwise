from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.domain.value_objects.second_sample import SecondSample
from speakwise.domain.value_objects.speech_metrics import FaixaRitmo, SpeechMetrics
from speakwise.domain.value_objects.word import Word


def palavra(
    texto: str = "olá", *, inicio: float = 0.0, fim: float = 0.5, confianca: float = 0.9
) -> Word:
    return Word(texto=texto, inicio_s=inicio, fim_s=fim, confianca=confianca)


def palavras_em_sequencia(textos: Sequence[str], duracao_cada_s: float = 0.5) -> list[Word]:
    """Palavras coladas, sem intervalo entre elas."""
    return [
        palavra(texto, inicio=i * duracao_cada_s, fim=(i + 1) * duracao_cada_s)
        for i, texto in enumerate(textos)
    ]


def palavras_em_um_minuto(quantidade: int) -> list[Word]:
    """`quantidade` palavras entre 0,0 s e 60,0 s, o que dá exatamente `quantidade` ppm."""
    instantaneas = [palavra(inicio=0.0, fim=0.0) for _ in range(quantidade - 1)]
    return [*instantaneas, palavra(inicio=59.5, fim=60.0)]


def amostra(segundo: int = 0, **campos: float) -> SecondSample:
    base = {
        "contato_visual": 0.8,
        "cabeca_baixa": 0.1,
        "maos_visiveis": 0.5,
        "gestos": 0.3,
        "postura": 0.9,
        "sorriso": 0.2,
    }
    return SecondSample(segundo=segundo, **{**base, **campos})  # type: ignore[arg-type]


def sessao(**campos: Any) -> PracticeSession:
    padrao: dict[str, Any] = {
        "id": "sessao-1",
        "criada_em": datetime(2026, 12, 15, 12, 0, tzinfo=UTC),
        "texto_id": None,
        "duracao_s": 30.0,
        "metricas_fala": SpeechMetrics(ritmo_ppm=150.0, faixa_ritmo=FaixaRitmo.DENTRO),
        "comparacao": None,
        "amostras_corporais": (),
        "caminho_audio": "data/audio/a.webm",
    }
    return PracticeSession(**{**padrao, **campos})
