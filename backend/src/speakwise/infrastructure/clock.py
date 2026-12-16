from datetime import UTC, datetime


class SystemClock:
    def agora(self) -> datetime:
        return datetime.now(UTC)
