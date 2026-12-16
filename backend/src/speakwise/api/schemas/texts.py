from pydantic import BaseModel


class PracticeTextResponse(BaseModel):
    id: str
    titulo: str
    conteudo: str
