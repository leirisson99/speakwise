from dataclasses import dataclass

from speakwise.domain.errors import InvalidValue


@dataclass(frozen=True)
class Word:
    texto: str
    inicio_s: float
    fim_s: float
    confianca: float

    def __post_init__(self) -> None:
        if self.fim_s < self.inicio_s:
            raise InvalidValue("O fim da palavra não pode vir antes do início.")
        if not 0 <= self.confianca <= 1:
            raise InvalidValue("A confiança da palavra deve estar entre 0 e 1.")
