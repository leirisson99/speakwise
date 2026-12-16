from dataclasses import dataclass

from speakwise.domain.errors import InvalidValue


@dataclass(frozen=True)
class TakeLimits:
    max_duracao_s: float = 300.0

    def __post_init__(self) -> None:
        if self.max_duracao_s <= 0:
            raise InvalidValue("O limite de duração do take deve ser maior que zero.")
