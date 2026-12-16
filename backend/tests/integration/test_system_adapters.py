from datetime import UTC, datetime, timedelta
from uuid import UUID

from speakwise.infrastructure.clock import SystemClock
from speakwise.infrastructure.ids import UuidIdGenerator


def test_relogio_devolve_hora_utc_com_fuso() -> None:
    agora = SystemClock().agora()

    assert agora.tzinfo is not None
    assert agora.utcoffset() == timedelta(0)
    assert abs(datetime.now(UTC) - agora) < timedelta(seconds=5)


def test_ids_sao_unicos_e_em_formato_uuid() -> None:
    gerador = UuidIdGenerator()

    ids = {gerador.novo_id() for _ in range(100)}

    assert len(ids) == 100
    assert all(UUID(i).version == 4 for i in ids)
