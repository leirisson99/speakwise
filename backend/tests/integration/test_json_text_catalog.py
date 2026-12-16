import json
from pathlib import Path

import pytest

from speakwise.domain.entities.practice_text import PracticeText
from speakwise.domain.services.normalization import normalizar_texto
from speakwise.infrastructure.catalog.json_text_catalog import JsonTextCatalog

TEXTOS_VERSIONADOS = Path(__file__).resolve().parents[2] / "textos" / "textos.json"


@pytest.fixture
def catalogo(tmp_path: Path) -> JsonTextCatalog:
    arquivo = tmp_path / "textos.json"
    arquivo.write_text(
        json.dumps(
            [
                {"id": "a", "titulo": "Texto A", "conteudo": "Primeiro texto."},
                {"id": "b", "titulo": "Texto B", "conteudo": "Segundo texto."},
            ]
        )
    )
    return JsonTextCatalog(arquivo)


def test_lista_os_textos_do_arquivo(catalogo: JsonTextCatalog) -> None:
    assert catalogo.listar() == (
        PracticeText("a", "Texto A", "Primeiro texto."),
        PracticeText("b", "Texto B", "Segundo texto."),
    )


def test_busca_por_id(catalogo: JsonTextCatalog) -> None:
    assert catalogo.buscar("b") == PracticeText("b", "Texto B", "Segundo texto.")


def test_busca_inexistente_devolve_none(catalogo: JsonTextCatalog) -> None:
    assert catalogo.buscar("z") is None


def test_textos_versionados_sao_validos() -> None:
    textos = JsonTextCatalog(TEXTOS_VERSIONADOS).listar()

    ids = [t.id for t in textos]
    assert len(textos) >= 3
    assert len(ids) == len(set(ids))
    assert all(t.titulo.strip() and normalizar_texto(t.conteudo) for t in textos)
