import pytest

from speakwise.application.use_cases.get_session import GetSession
from speakwise.domain.errors import SessionNotFound
from tests.builders import sessao
from tests.fakes import InMemorySessionRepository


def test_devolve_a_sessao_salva() -> None:
    repositorio = InMemorySessionRepository()
    salva = sessao(id="abc")
    repositorio.salvar(salva)

    assert GetSession(repositorio).executar("abc") == salva


def test_inexistente_lanca_session_not_found() -> None:
    with pytest.raises(SessionNotFound):
        GetSession(InMemorySessionRepository()).executar("nao-existe")
