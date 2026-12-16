from datetime import datetime
from typing import Protocol


class Clock(Protocol):
    def agora(self) -> datetime:
        """Instante atual em UTC, com fuso horário."""
        ...
