from dataclasses import dataclass, fields

from speakwise.domain.errors import InvalidValue


@dataclass(frozen=True)
class SecondSample:
    """Proporção dos quadros de um segundo que satisfazem cada métrica corporal (0 a 1)."""

    segundo: int
    contato_visual: float
    cabeca_baixa: float
    maos_visiveis: float
    gestos: float
    postura: float
    sorriso: float

    def __post_init__(self) -> None:
        if self.segundo < 0:
            raise InvalidValue("O segundo da amostra não pode ser negativo.")
        for campo in fields(self):
            if campo.name != "segundo" and not 0 <= getattr(self, campo.name) <= 1:
                raise InvalidValue(f"{campo.name} deve estar entre 0 e 1.")
