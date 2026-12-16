from dataclasses import dataclass

from speakwise.domain.errors import InvalidValue

VICIOS_PADRAO = frozenset(
    {"né", "tipo", "então", "assim", "hum", "ah", "éh", "sabe", "entendeu", "basicamente"}
)


@dataclass(frozen=True)
class SpeechConfig:
    vicios: frozenset[str] = VICIOS_PADRAO
    pausa_longa_s: float = 0.8
    confianca_minima: float = 0.5
    ritmo_minimo_ppm: float = 130.0
    ritmo_maximo_ppm: float = 170.0

    def __post_init__(self) -> None:
        if self.pausa_longa_s <= 0:
            raise InvalidValue("A pausa longa deve ser maior que zero.")
        if not 0 <= self.confianca_minima <= 1:
            raise InvalidValue("A confiança mínima deve estar entre 0 e 1.")
        if self.ritmo_minimo_ppm > self.ritmo_maximo_ppm:
            raise InvalidValue("O ritmo mínimo não pode passar do máximo.")
