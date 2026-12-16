import pytest

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.take_limits import TakeLimits


def test_padrao_e_300_segundos() -> None:
    assert TakeLimits().max_duracao_s == 300


@pytest.mark.parametrize("limite", [0.0, -5.0])
def test_rejeita_limite_nao_positivo(limite: float) -> None:
    with pytest.raises(InvalidValue):
        TakeLimits(max_duracao_s=limite)
