from strands.models.openai import OpenAIModel

from speakwise.infrastructure.config import Settings


def build_llm_model(settings: Settings) -> OpenAIModel:
    # O OpenRouter fala o protocolo da OpenAI; o Strands só abre a conexão
    # quando o modelo é invocado, então construir aqui não faz chamada de rede.
    return OpenAIModel(
        client_args={
            "api_key": settings.openrouter_api_key.get_secret_value(),
            "base_url": settings.openrouter_base_url,
        },
        model_id=settings.openrouter_model,
    )
