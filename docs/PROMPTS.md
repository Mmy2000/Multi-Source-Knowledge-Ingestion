# AI Tool Usage Notes

### 1. Render markdown in answers

> "ok if i want to make it more documented than that"

Applied to `components/knowledge/ui.tsx` — replaced plain `<p>` text with `<ReactMarkdown>` and a custom component map (`doc-h1`, `doc-h2`, `doc-p`, `doc-ul`, `doc-code`, `doc-pre`, `doc-blockquote`). Added `@tailwindcss/typography` and `react-markdown` as dependencies.


### 2. Add a documented answer component with structured rendering

> "ok if i want to make it more documented than that" (follow-up on markdown rendering)

Applied to `components/knowledge/DocumentedAnswer.tsx` — renders the answer in an article layout with a confidence bar, styled markdown body, and a numbered sources section that matches the `[N]` citation markers in the answer text. Swapped `<AnswerView>` for `<DocumentedAnswer>` in `QueryPanel.tsx`.