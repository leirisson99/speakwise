from dataclasses import dataclass
from enum import Enum

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.word import Word


class FaixaRitmo(Enum):
    ABAIXO = "abaixo"
    DENTRO = "dentro"
    ACIMA = "acima"


@dataclass(frozen=True)
class Pausa:
    inicio_s: float
    fim_s: float

    def __post_init__(self) -> None:
        if self.fim_s < self.inicio_s:
            raise InvalidValue("O fim da pausa não pode vir antes do início.")

    @property
    def duracao_s(self) -> float:
        return self.fim_s - self.inicio_s


@dataclass(frozen=True)
class VicioContado:
    termo: str
    quantidade: int

    def __post_init__(self) -> None:
        if self.quantidade < 1:
            raise InvalidValue("A quantidade de um vício contado deve ser ao menos 1.")


@dataclass(frozen=True)
class SpeechMetrics:
    ritmo_ppm: float
    faixa_ritmo: FaixaRitmo | None
    vicios: tuple[VicioContado, ...] = ()
    pausas_longas: tuple[Pausa, ...] = ()
    palavras_pouco_claras: tuple[Word, ...] = ()

    def __post_init__(self) -> None:
        if self.ritmo_ppm < 0:
            raise InvalidValue("O ritmo não pode ser negativo.")

    @property
    def total_vicios(self) -> int:
        return sum(vicio.quantidade for vicio in self.vicios)
