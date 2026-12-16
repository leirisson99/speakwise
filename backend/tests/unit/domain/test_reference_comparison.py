import dataclasses

import pytest

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.reference_comparison import (
    Insercao,
    Omissao,
    ReferenceComparison,
    Troca,
)


def test_rejeita_wer_negativo() -> None:
    with pytest.raises(InvalidValue):
        ReferenceComparison(wer=-0.1, clareza=1.0)


@pytest.mark.parametrize("clareza", [-0.1, 1.1])
def test_rejeita_clareza_fora_de_0_a_1(clareza: float) -> None:
    with pytest.raises(InvalidValue):
        ReferenceComparison(wer=0.0, clareza=clareza)


def test_aceita_wer_acima_de_1() -> None:
    assert ReferenceComparison(wer=1.5, clareza=0.0).wer == 1.5


def test_guarda_trocas_omissoes_e_insercoes() -> None:
    comparacao = ReferenceComparison(
        wer=0.5,
        clareza=0.5,
        trocas=(Troca(posicao=1, esperada="gosto", falada="gosta"),),
        omissoes=(Omissao(posicao=4, esperada="quente"),),
        insercoes=(Insercao(posicao=3, falada="muito"),),
    )

    assert comparacao.trocas[0].falada == "gosta"
    assert comparacao.omissoes[0].esperada == "quente"
    assert comparacao.insercoes[0].falada == "muito"


def test_comparacao_e_imutavel() -> None:
    comparacao = ReferenceComparison(wer=0.0, clareza=1.0)

    with pytest.raises(dataclasses.FrozenInstanceError):
        comparacao.wer = 0.5  # type: ignore[misc]
