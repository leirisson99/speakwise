from dataclasses import dataclass

from speakwise.domain.errors import InvalidValue


@dataclass(frozen=True)
class Troca:
    posicao: int
    esperada: str
    falada: str


@dataclass(frozen=True)
class Omissao:
    posicao: int
    esperada: str


@dataclass(frozen=True)
class Insercao:
    posicao: int
    falada: str


@dataclass(frozen=True)
class ReferenceComparison:
    wer: float
    clareza: float
    trocas: tuple[Troca, ...] = ()
    omissoes: tuple[Omissao, ...] = ()
    insercoes: tuple[Insercao, ...] = ()

    def __post_init__(self) -> None:
        if self.wer < 0:
            raise InvalidValue("O WER não pode ser negativo.")
        if not 0 <= self.clareza <= 1:
            raise InvalidValue("A clareza deve estar entre 0 e 1.")
