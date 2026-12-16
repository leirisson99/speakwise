from speakwise.domain.services.normalization import normalizar_texto


def test_ignora_maiusculas_e_pontuacao() -> None:
    assert normalizar_texto("Né?") == "né"


def test_colapsa_espacos() -> None:
    assert normalizar_texto("  eu   gosto \n de café ") == "eu gosto de café"


def test_mantem_acentos() -> None:
    assert normalizar_texto("é") != normalizar_texto("e")


def test_unifica_acentos_decompostos() -> None:
    assert normalizar_texto("café") == normalizar_texto("café")


def test_pontuacao_entre_palavras_vira_separador() -> None:
    assert normalizar_texto("guarda-chuva, sim.") == "guarda chuva sim"
