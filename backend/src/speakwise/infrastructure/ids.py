from uuid import uuid4


class UuidIdGenerator:
    def novo_id(self) -> str:
        return str(uuid4())
