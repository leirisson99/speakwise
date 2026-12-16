import dataclasses

import pytest

from speakwise.domain.entities.practice_text import PracticeText


def test_texto_de_treino_e_imutavel() -> None:
    texto = PracticeText(id="apresentacao", titulo="Apresentação", conteudo="Olá, eu sou...")

    with pytest.raises(dataclasses.FrozenInstanceError):
        texto.titulo = "Outro"  # type: ignore[misc]
