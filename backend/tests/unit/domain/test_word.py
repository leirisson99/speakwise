import dataclasses

import pytest

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.word import Word


def test_rejeita_fim_antes_do_inicio() -> None:
    with pytest.raises(InvalidValue):
        Word(texto="oi", inicio_s=2.0, fim_s=1.9, confianca=0.9)


@pytest.mark.parametrize("confianca", [-0.01, 1.01])
def test_rejeita_confianca_fora_de_0_a_1(confianca: float) -> None:
    with pytest.raises(InvalidValue):
        Word(texto="oi", inicio_s=0.0, fim_s=0.5, confianca=confianca)


@pytest.mark.parametrize("confianca", [0.0, 1.0])
def test_aceita_confianca_nos_limites(confianca: float) -> None:
    assert Word(texto="oi", inicio_s=0.0, fim_s=0.5, confianca=confianca).confianca == confianca


def test_aceita_palavra_de_duracao_zero() -> None:
    assert Word(texto="oi", inicio_s=1.0, fim_s=1.0, confianca=0.9).fim_s == 1.0


def test_palavra_e_imutavel() -> None:
    palavra = Word(texto="oi", inicio_s=0.0, fim_s=0.5, confianca=0.9)

    with pytest.raises(dataclasses.FrozenInstanceError):
        palavra.texto = "tchau"  # type: ignore[misc]
