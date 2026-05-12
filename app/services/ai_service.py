from anthropic import Anthropic

from app.core.config import settings
from app.utils.prompts import build_guest_prompt


class AIService:

    client = Anthropic(
        api_key=settings.ANTHROPIC_API_KEY
    )

    @classmethod
    async def generate_reply(
        cls,
        guest_name: str,
        message: str,
        query_type: str,
        property_context: str
    ) -> str:

        prompt = build_guest_prompt(
            guest_name=guest_name,
            message=message,
            query_type=query_type,
            property_context=property_context
        )

        MODELS = [
            "claude-sonnet-4-20250514",
            "claude-3-5-sonnet-latest",
            "claude-3-haiku-20240307"
        ]

        for model in MODELS:
            try:
                response = cls.client.messages.create(
                    model=model,
                    max_tokens=300,
                    temperature=0.2,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                return response.content[0].text
            except Exception as e:
                import logging
                logging.warning(f"Model {model} failed. Falling back. Error: {e}")
                continue

        return "System fallback: We are currently experiencing high volume. An agent will review your request shortly."