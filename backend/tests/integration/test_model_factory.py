import socket
from typing import NoReturn

import pytest

from speakwise.infrastructure.config import Settings
from speakwise.infrastructure.llm.model_factory import build_llm_model


def test_usa_base_url_e_modelo_das_settings() -> None:
    settings = Settings(
        _env_file=None,
        openrouter_base_url="https://exemplo.test/v1",
        openrouter_model="provedor/modelo",
    )

    modelo = build_llm_model(settings)

    assert modelo.client_args is not None
    assert modelo.client_args["base_url"] == "https://exemplo.test/v1"
    assert modelo.get_config()["model_id"] == "provedor/modelo"


def test_construir_o_modelo_nao_abre_conexao(monkeypatch: pytest.MonkeyPatch) -> None:
    def sem_rede(*_: object, **__: object) -> NoReturn:
        raise AssertionError("tentou abrir conexão de rede")

    monkeypatch.setattr(socket.socket, "connect", sem_rede)

    build_llm_model(Settings(_env_file=None))
