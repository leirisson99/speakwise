from speakwise.application.use_cases.list_practice_texts import ListPracticeTexts
from speakwise.domain.entities.practice_text import PracticeText
from tests.fakes import InMemoryTextCatalog


def test_lista_os_textos_do_catalogo() -> None:
    textos = [PracticeText("a", "A", "um"), PracticeText("b", "B", "dois")]

    assert ListPracticeTexts(InMemoryTextCatalog(textos)).executar() == tuple(textos)


def test_catalogo_vazio_devolve_lista_vazia() -> None:
    assert ListPracticeTexts(InMemoryTextCatalog()).executar() == ()
