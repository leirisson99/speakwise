from collections import Counter
from collections.abc import Sequence
from itertools import pairwise

from speakwise.domain.services.normalization import normalizar_texto
from speakwise.domain.value_objects.speech_config import SpeechConfig
from speakwise.domain.value_objects.speech_metrics import (
    FaixaRitmo,
    Pausa,
    SpeechMetrics,
    VicioContado,
)
from speakwise.domain.value_objects.word import Word

SEGUNDOS_POR_MINUTO = 60


class SpeechAnalyzer:
    def __init__(self, config: SpeechConfig | None = None) -> None:
        self._config = config or SpeechConfig()

    def analisar(self, palavras: Sequence[Word]) -> SpeechMetrics:
        ritmo_ppm = self._ritmo(palavras)
        return SpeechMetrics(
            ritmo_ppm=ritmo_ppm,
            faixa_ritmo=self._faixa(ritmo_ppm),
            vicios=self._vicios(palavras),
            pausas_longas=self._pausas_longas(palavras),
            palavras_pouco_claras=self._pouco_claras(palavras),
        )

    def _vicios(self, palavras: Sequence[Word]) -> tuple[VicioContado, ...]:
        vicios = {normalizar_texto(vicio) for vicio in self._config.vicios}
        contagem = Counter(
            termo for palavra in palavras if (termo := normalizar_texto(palavra.texto)) in vicios
        )
        ordenados = sorted(contagem.items(), key=lambda item: (-item[1], item[0]))
        return tuple(VicioContado(termo, quantidade) for termo, quantidade in ordenados)

    def _faixa(self, ritmo_ppm: float) -> FaixaRitmo | None:
        if ritmo_ppm == 0:
            return None
        if ritmo_ppm < self._config.ritmo_minimo_ppm:
            return FaixaRitmo.ABAIXO
        if ritmo_ppm > self._config.ritmo_maximo_ppm:
            return FaixaRitmo.ACIMA
        return FaixaRitmo.DENTRO

    def _pausas_longas(self, palavras: Sequence[Word]) -> tuple[Pausa, ...]:
        # Arredonda a milissegundos: 1,8 - 1,0 em ponto flutuante dá 0,7999..., e o
        # limite de 0,8 s precisa valer exatamente.
        return tuple(
            Pausa(inicio_s=atual.fim_s, fim_s=proxima.inicio_s)
            for atual, proxima in pairwise(palavras)
            if round(proxima.inicio_s - atual.fim_s, 3) >= self._config.pausa_longa_s
        )

    def _pouco_claras(self, palavras: Sequence[Word]) -> tuple[Word, ...]:
        return tuple(p for p in palavras if p.confianca < self._config.confianca_minima)

    def _ritmo(self, palavras: Sequence[Word]) -> float:
        if not palavras:
            return 0.0
        duracao_s = palavras[-1].fim_s - palavras[0].inicio_s
        if duracao_s <= 0:
            return 0.0
        return len(palavras) / duracao_s * SEGUNDOS_POR_MINUTO
