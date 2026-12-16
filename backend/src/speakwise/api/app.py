from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from speakwise.api.error_handlers import tratar_erro_de_dominio
from speakwise.api.routes import health
from speakwise.domain.errors import SpeakwiseError
from speakwise.infrastructure.config import Settings


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(title="Speakwise")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(SpeakwiseError, tratar_erro_de_dominio)
    app.include_router(health.router)
    return app
