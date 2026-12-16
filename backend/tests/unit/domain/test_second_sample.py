import dataclasses

import pytest

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.second_sample import SecondSample

PROPORCOES = ["contato_visual", "cabeca_baixa", "maos_visiveis", "gestos", "postura", "sorriso"]


def amostra(**campos: float) -> SecondSample:
    base = dict.fromkeys(PROPORCOES, 0.5)
    return SecondSample(segundo=0, **{**base, **campos})  # type: ignore[arg-type]


@pytest.mark.parametrize("campo", PROPORCOES)
@pytest.mark.parametrize("valor", [-0.01, 1.01])
def test_rejeita_proporcao_fora_de_0_a_1(campo: str, valor: float) -> None:
    with pytest.raises(InvalidValue):
        amostra(**{campo: valor})


@pytest.mark.parametrize("valor", [0.0, 1.0])
def test_aceita_proporcao_nos_limites(valor: float) -> None:
    assert amostra(contato_visual=valor).contato_visual == valor


def test_rejeita_segundo_negativo() -> None:
    with pytest.raises(InvalidValue):
        SecondSample(
            segundo=-1,
            contato_visual=0.5,
            cabeca_baixa=0.5,
            maos_visiveis=0.5,
            gestos=0.5,
            postura=0.5,
            sorriso=0.5,
        )


def test_amostra_e_imutavel() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        amostra().gestos = 0.9  # type: ignore[misc]
