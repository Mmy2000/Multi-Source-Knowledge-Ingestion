from app.services.ai.LLMStrategy import LLMStrategy


class ExtractiveStrategy(LLMStrategy):
    """No-API fallback — pulls the best matching chunk directly."""

    def model_name(self) -> str:
        return "extractive"

    def provider_name(self) -> str:
        return "none"

    async def complete(self, system: str, user: str, temperature: float) -> str:
        # Not used directly — AnswerService bypasses complete() for extractive.
        raise NotImplementedError