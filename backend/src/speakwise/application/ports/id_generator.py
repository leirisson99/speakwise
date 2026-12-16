from typing import Protocol


class IdGenerator(Protocol):
    def novo_id(self) -> str: ...
