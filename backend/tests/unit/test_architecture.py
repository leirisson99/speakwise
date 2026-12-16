"""Garante a regra de dependência da Clean Architecture: tudo aponta para dentro."""

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "speakwise"

ALLOWED_LAYER_IMPORTS = {
    "domain": set(),
    "application": {"domain"},
    "infrastructure": {"domain", "application"},
    "api": {"domain", "application", "infrastructure"},
}
LAYERS = set(ALLOWED_LAYER_IMPORTS)


def _imported_layers(file: Path) -> set[str]:
    layers: set[str] = set()
    for node in ast.walk(ast.parse(file.read_text())):
        modules: list[str] = []
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            modules = [node.module]
        for module in modules:
            parts = module.split(".")
            if parts[0] == "speakwise" and len(parts) > 1 and parts[1] in LAYERS:
                layers.add(parts[1])
    return layers


@pytest.mark.parametrize("layer", sorted(LAYERS))
def test_camada_so_importa_camadas_permitidas(layer: str) -> None:
    allowed = ALLOWED_LAYER_IMPORTS[layer] | {layer}

    violations = [
        f"{file.relative_to(SRC)} importa {sorted(imported - allowed)}"
        for file in (SRC / layer).rglob("*.py")
        if (imported := _imported_layers(file)) - allowed
    ]

    assert violations == []
