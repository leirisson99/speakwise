from speakwise.application.ports.session_repository import SessionRepository
from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.domain.errors import SessionNotFound


class GetSession:
    def __init__(self, sessions: SessionRepository) -> None:
        self._sessions = sessions

    def executar(self, id_sessao: str) -> PracticeSession:
        sessao = self._sessions.buscar(id_sessao)
        if sessao is None:
            raise SessionNotFound("Sessão não encontrada.")
        return sessao
