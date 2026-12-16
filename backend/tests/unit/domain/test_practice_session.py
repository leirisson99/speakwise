import dataclasses
from datetime import datetime

import pytest

from speakwise.domain.errors import InvalidValue
from tests.builders import sessao


def test_rejeita_duracao_negativa() -> None:
    with pytest.raises(InvalidValue):
        sessao(duracao_s=-1.0)


def test_rejeita_data_sem_fuso() -> None:
    with pytest.raises(InvalidValue):
        sessao(criada_em=datetime(2026, 12, 15, 12, 0))


def test_sessao_e_imutavel() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        sessao().duracao_s = 10.0  # type: ignore[misc]
