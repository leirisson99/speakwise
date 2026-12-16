from typing import Protocol

from speakwise.domain.entities.practice_session import PracticeSession


class SessionRepository(Protocol):
    def salvar(self, sessao: PracticeSession) -> None: ...

    def buscar(self, id_sessao: str) -> PracticeSession | None: ...
