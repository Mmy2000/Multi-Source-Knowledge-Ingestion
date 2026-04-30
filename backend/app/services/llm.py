from openai import AsyncOpenAI

from app.core.config import Settings
from app.services.retrieval import RetrievedChunk

SMALL_TALK_TRIGGERS = {
    "how are you", "how r u", "hello", "hi", "hey", "good morning",
    "good evening", "good afternoon", "what's up", "sup", "who are you",
    "what are you", "thanks", "thank you", "bye", "goodbye",
}


class AnswerService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if settings.gemini_api_key:
            self.client = AsyncOpenAI(
                api_key=settings.gemini_api_key,
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            )
        else:
            self.client = None

    def _is_small_talk(self, question: str) -> bool:
        q = question.lower().strip().rstrip("?!.")
        return q in SMALL_TALK_TRIGGERS or (
            len(q.split()) <= 2 and any(t in q for t in SMALL_TALK_TRIGGERS)
        )

    async def answer(self, question: str, chunks: list[RetrievedChunk]) -> tuple[str, float, str]:
        if self._is_small_talk(question):
            return await self._answer_small_talk(question)
        if not chunks:
            return "I could not find relevant knowledge base context for that question.", 0.0, "No chunks matched."
        if self.client:
            return await self._answer_with_gemini(question, chunks)
        return self._extractive_answer(question, chunks)

    async def _answer_small_talk(self, question: str) -> tuple[str, float, str]:
        if not self.client:
            return "Hello! How can I help you today?", 1.0, "Small talk fallback."
        response = await self.client.chat.completions.create(
            model=self.settings.gemini_chat_model,
            messages=[
                {"role": "system", "content": "You are a friendly knowledge-base assistant. Respond naturally to greetings and small talk, then offer to help with questions about the knowledge base."},
                {"role": "user", "content": question},
            ],
            temperature=0.7,
        )
        answer = response.choices[0].message.content or ""
        return answer, 1.0, "Small talk — no retrieval needed."

    async def _answer_with_gemini(self, question: str, chunks: list[RetrievedChunk]) -> tuple[str, float, str]:
        context = "\n\n".join(
            f"[{index + 1}] {item.chunk.document.title} ({item.chunk.document.source_type})\n{item.chunk.text}"
            for index, item in enumerate(chunks)
        )
        prompt = (
            "Answer using only the supplied context. Cite bracketed source numbers inline. "
            "If the context is ambiguous or incomplete, state what is missing.\n\n"
            f"Question: {question}\n\nContext:\n{context}"
        )
        response = await self.client.chat.completions.create(
            model=self.settings.gemini_chat_model,
            messages=[
                {"role": "system", "content": "You are a precise knowledge-base copilot."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        answer = response.choices[0].message.content or ""
        confidence = min(0.98, max(item.score for item in chunks))
        return answer, round(confidence, 2), "LLM answer grounded in top semantic and keyword matches."

    def _extractive_answer(self, question: str, chunks: list[RetrievedChunk]) -> tuple[str, float, str]:
        best = chunks[0]
        snippets = " ".join(item.chunk.text[:360] for item in chunks[:3])
        answer = (
            "Based on the available sources, the strongest matching context says: "
            f"{best.chunk.text[:700]}"
        )
        if len(snippets) > len(best.chunk.text):
            answer += "\n\nRelated context also appears in the cited sources."
        confidence = min(0.9, max(0.2, best.score))
        return answer, round(confidence, 2), "Fallback extractive response because GEMINI_API_KEY is not configured."