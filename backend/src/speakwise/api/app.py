from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from speakwise.api.dependencies import Container
from speakwise.api.error_handlers import tratar_erro_de_dominio, tratar_requisicao_invalida
from speakwise.api.routes import health, sessions, texts
from speakwise.domain.errors import SpeakwiseError
from speakwise.infrastructure.config import Settings


def create_app(settings: Settings, container: Container | None = None) -> FastAPI:
    app = FastAPI(title="Speakwise")
    app.state.settings = settings
    app.state.container = container
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(SpeakwiseError, tratar_erro_de_dominio)
    app.add_exception_handler(RequestValidationError, tratar_requisicao_invalida)
    app.include_router(health.router)
    app.include_router(texts.router)
    app.include_router(sessions.router)
    return app
