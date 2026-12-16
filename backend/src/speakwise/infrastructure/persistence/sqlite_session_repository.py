import sqlite3
from contextlib import closing
from pathlib import Path

from speakwise.domain.entities.practice_session import PracticeSession
from speakwise.infrastructure.persistence.session_record_mapper import SessionRecordMapper

# Métricas em JSON: campos novos (momentos, feedback) entram sem migração de esquema.
_ESQUEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    criada_em TEXT NOT NULL,
    texto_id TEXT,
    duracao_s REAL NOT NULL,
    caminho_audio TEXT NOT NULL,
    fala TEXT NOT NULL,
    comparacao TEXT,
    corpo TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sessions_criada_em ON sessions (criada_em);
"""

_COLUNAS = (
    "id",
    "criada_em",
    "texto_id",
    "duracao_s",
    "caminho_audio",
    "fala",
    "comparacao",
    "corpo",
)


class SqliteSessionRepository:
    def __init__(self, caminho: Path) -> None:
        self._caminho = caminho
        self._mapper = SessionRecordMapper()
        caminho.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._conectar()) as conexao:
            conexao.executescript(_ESQUEMA)

    def salvar(self, sessao: PracticeSession) -> None:
        linha = self._mapper.para_linha(sessao)
        colunas = ", ".join(_COLUNAS)
        marcadores = ", ".join(f":{coluna}" for coluna in _COLUNAS)
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                f"INSERT OR REPLACE INTO sessions ({colunas}) VALUES ({marcadores})", linha
            )

    def buscar(self, id_sessao: str) -> PracticeSession | None:
        with closing(self._conectar()) as conexao:
            conexao.row_factory = sqlite3.Row
            registro = conexao.execute(
                "SELECT * FROM sessions WHERE id = ?", (id_sessao,)
            ).fetchone()
        return self._mapper.da_linha(dict(registro)) if registro else None

    def _conectar(self) -> sqlite3.Connection:
        # Uma conexão por operação: as rotas rodam em threads e o sqlite3 não as compartilha.
        return sqlite3.connect(self._caminho)
