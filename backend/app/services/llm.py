

from app.core.config import Settings
from app.services.retrieval import RetrievedChunk
from app.services.ai.ExtractiveStrategy import ExtractiveStrategy
from app.services.ai.GeminiStrategy import GeminiStrategy
from app.services.ai.LLMStrategy import LLMStrategy
from app.services.ai.OpenAIStrategy import OpenAIStrategy

AnswerResult = tuple[str, float, str]

SMALL_TALK_TRIGGERS = {
    "how are you", "how r u", "hello", "hi", "hey", "good morning",
    "good evening", "good afternoon", "what's up", "sup", "who are you",
    "what are you", "thanks", "thank you", "bye", "goodbye",
}

def build_strategy(settings: Settings) -> LLMStrategy:
    """Priority: OpenAI → Gemini → Extractive fallback."""
    if settings.openai_api_key:
        return OpenAIStrategy(settings)
    if settings.gemini_api_key:
        return GeminiStrategy(settings)
    return ExtractiveStrategy()

class AnswerService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.strategy = build_strategy(settings)

    def _is_small_talk(self, question: str) -> bool:
        q = question.lower().strip().rstrip("?!.")
        return q in SMALL_TALK_TRIGGERS or (
            len(q.split()) <= 2 and any(t in q for t in SMALL_TALK_TRIGGERS)
        )

    async def answer(self, question: str, chunks: list[RetrievedChunk]) -> AnswerResult:
        if self._is_small_talk(question):
            return await self._answer_small_talk(question)
        if not chunks:
            return "I could not find relevant knowledge base context for that question.", 0.0, "No chunks matched."
        if isinstance(self.strategy, ExtractiveStrategy):
            return self._extractive_answer(chunks)
        return await self._answer_with_llm(question, chunks)

    async def _answer_small_talk(self, question: str) -> AnswerResult:
        if isinstance(self.strategy, ExtractiveStrategy):
            return "Hello! How can I help you today?", 1.0, "Small talk fallback — no AI provider configured."
        answer = await self.strategy.complete(
            system="You are a friendly knowledge-base assistant. Respond naturally to greetings and small talk, then offer to help with questions about the knowledge base.",
            user=question,
            temperature=0.7,
        )
        return answer, 1.0, f"Small talk — no retrieval needed. (provider: {self.strategy.provider_name()})"

    async def _answer_with_llm(self, question: str, chunks: list[RetrievedChunk]) -> AnswerResult:
        context = "\n\n".join(
            f"[{index + 1}] {item.chunk.document.title} ({item.chunk.document.source_type})\n{item.chunk.text}"
            for index, item in enumerate(chunks)
        )
        answer = await self.strategy.complete(
            system="You are a precise knowledge-base copilot.",
            user=(
                "Answer using only the supplied context. Cite bracketed source numbers inline. "
                "If the context is ambiguous or incomplete, state what is missing.\n\n"
                f"Question: {question}\n\nContext:\n{context}"
            ),
            temperature=0.2,
        )
        confidence = min(0.98, max(item.score for item in chunks))
        return answer, round(confidence, 2), f"LLM answer grounded in top semantic and keyword matches. (provider: {self.strategy.provider_name()})"

    def _extractive_answer(self, chunks: list[RetrievedChunk]) -> AnswerResult:
        best = chunks[0]
        snippets = " ".join(item.chunk.text[:360] for item in chunks[:3])
        answer = (
            "Based on the available sources, the strongest matching context says: "
            f"{best.chunk.text[:700]}"
        )
        if len(snippets) > len(best.chunk.text):
            answer += "\n\nRelated context also appears in the cited sources."
        confidence = min(0.9, max(0.2, best.score))
        return answer, round(confidence, 2), "Fallback extractive response — no AI provider configured."