from collections.abc import Sequence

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
