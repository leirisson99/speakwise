from pathlib import Path

import pytest

from speakwise.infrastructure.storage.local_audio_storage import LocalAudioStorage


@pytest.fixture
def armazenamento(tmp_path: Path) -> LocalAudioStorage:
    return LocalAudioStorage(tmp_path / "audio")


def test_grava_com_nome_gerado_pelo_sistema(
    armazenamento: LocalAudioStorage, tmp_path: Path
) -> None:
    primeiro = armazenamento.salvar(b"um", ".webm")
    segundo = armazenamento.salvar(b"dois", ".webm")

    assert primeiro != segundo
    assert primeiro.parent == tmp_path / "audio"
    assert primeiro.suffix == ".webm"
    assert primeiro.read_bytes() == b"um"
    assert segundo.read_bytes() == b"dois"


@pytest.mark.parametrize(
    ("pedida", "gravada"),
    [
        (".WEBM", ".webm"),
        ("../../etc/passwd", ".bin"),
        ("webm", ".bin"),
        (".", ".bin"),
        ("", ".bin"),
    ],
)
def test_sanitiza_a_extensao(armazenamento: LocalAudioStorage, pedida: str, gravada: str) -> None:
    caminho = armazenamento.salvar(b"x", pedida)

    assert caminho.suffix == gravada
    assert caminho.parent.name == "audio"


def test_cria_a_pasta_se_nao_existir(tmp_path: Path) -> None:
    pasta = tmp_path / "a" / "b"

    LocalAudioStorage(pasta)

    assert pasta.is_dir()


def test_remover_apaga_o_arquivo(armazenamento: LocalAudioStorage) -> None:
    caminho = armazenamento.salvar(b"x", ".webm")

    armazenamento.remover(caminho)

    assert not caminho.exists()


def test_remover_arquivo_inexistente_nao_falha(armazenamento: LocalAudioStorage) -> None:
    armazenamento.remover(Path("nao/existe.webm"))


def test_remover_ignora_caminho_fora_da_pasta(
    armazenamento: LocalAudioStorage, tmp_path: Path
) -> None:
    de_fora = tmp_path / "importante.txt"
    de_fora.write_text("não apagar")

    armazenamento.remover(de_fora)

    assert de_fora.exists()
