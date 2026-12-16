import pytest

from speakwise.domain.errors import InvalidValue
from speakwise.domain.value_objects.speech_config import SpeechConfig


def test_padroes_da_spec() -> None:
    config = SpeechConfig()

    assert config.vicios == {
        "né", "tipo", "então", "assim", "hum", "ah", "éh", "sabe", "entendeu", "basicamente",
    }  # fmt: skip
    assert config.pausa_longa_s == 0.8
    assert config.confianca_minima == 0.5
    assert (config.ritmo_minimo_ppm, config.ritmo_maximo_ppm) == (130, 170)


@pytest.mark.parametrize("pausa", [0.0, -1.0])
def test_rejeita_pausa_longa_nao_positiva(pausa: float) -> None:
    with pytest.raises(InvalidValue):
        SpeechConfig(pausa_longa_s=pausa)


def test_rejeita_faixa_de_ritmo_invertida() -> None:
    with pytest.raises(InvalidValue):
        SpeechConfig(ritmo_minimo_ppm=170, ritmo_maximo_ppm=130)


def test_rejeita_confianca_minima_fora_de_0_a_1() -> None:
    with pytest.raises(InvalidValue):
        SpeechConfig(confianca_minima=1.5)
