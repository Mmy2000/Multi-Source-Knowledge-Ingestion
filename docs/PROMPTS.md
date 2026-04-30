# AI Tool Usage Notes

### 1. Render markdown in answers

> "ok if i want to make it more documented than that"

Applied to `components/knowledge/ui.tsx` — replaced plain `<p>` text with `<ReactMarkdown>` and a custom component map (`doc-h1`, `doc-h2`, `doc-p`, `doc-ul`, `doc-code`, `doc-pre`, `doc-blockquote`). Added `@tailwindcss/typography` and `react-markdown` as dependencies.


### 2. Add a documented answer component with structured rendering

> "ok if i want to make it more documented than that" (follow-up on markdown rendering)

Applied to `components/knowledge/DocumentedAnswer.tsx` — renders the answer in an article layout with a confidence bar, styled markdown body, and a numbered sources section that matches the `[N]` citation markers in the answer text. Swapped `<AnswerView>` for `<DocumentedAnswer>` in `QueryPanel.tsx`.

### 3. Support both OpenAI and Gemini with automatic fallback

> "i want make it support two ai gemini and openai if founded"

Applied to `services/answer.py` — replaced the single-provider client setup with `_init_client()` which tries OpenAI first, then Gemini, then falls back to extractive answers. Priority: `OPENAI_API_KEY` → `GEMINI_API_KEY` → local fallback. Merged `_answer_with_gemini()` and the OpenAI equivalent into a single `_answer_with_llm()` method since both providers speak the OpenAI-compatible API. Added a `_chat_model` property that returns the correct model string for whichever provider is active. The `reasoning` field in every response now includes `(provider: openai|gemini)` so the active provider is visible in the UI.

Required `Settings` fields:
```python
openai_api_key: str = ""
openai_chat_model: str = "gpt-4o-mini"
gemini_api_key: str = ""
gemini_chat_model: str = "gemini-2.0-flash"
```

