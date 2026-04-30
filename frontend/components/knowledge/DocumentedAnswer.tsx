// components/knowledge/DocumentedAnswer.tsx
"use client";

import ReactMarkdown from "react-markdown";
import { QueryResponse } from "@/types";

export function DocumentedAnswer({ answer }: { answer: QueryResponse }) {
  const confidence = Math.round(answer.confidence * 100);

  return (
    <article className="doc-article">
      {/* Header */}
      <div className="doc-header">
        <div className="doc-confidence">
          <div
            className="doc-confidence-bar"
            style={{ width: `${confidence}%` }}
          />
          <span className="doc-confidence-label">
            {confidence}% confidence
          </span>
        </div>
        {answer.reasoning && (
          <p className="doc-reasoning">{answer.reasoning}</p>
        )}
      </div>

      {/* Body — rendered markdown */}
      <div className="doc-body">
        <ReactMarkdown
          components={{
            h1: ({ children }) => <h1 className="doc-h1">{children}</h1>,
            h2: ({ children }) => <h2 className="doc-h2">{children}</h2>,
            h3: ({ children }) => <h3 className="doc-h3">{children}</h3>,
            p: ({ children }) => <p className="doc-p">{children}</p>,
            ul: ({ children }) => <ul className="doc-ul">{children}</ul>,
            ol: ({ children }) => <ol className="doc-ol">{children}</ol>,
            li: ({ children }) => <li className="doc-li">{children}</li>,
            strong: ({ children }) => (
              <strong className="doc-strong">{children}</strong>
            ),
            code: ({ children, className }) => {
              const isBlock = className?.includes("language-");
              return isBlock ? (
                <pre className="doc-pre">
                  <code>{children}</code>
                </pre>
              ) : (
                <code className="doc-code">{children}</code>
              );
            },
            blockquote: ({ children }) => (
              <blockquote className="doc-blockquote">{children}</blockquote>
            ),
          }}
        >
          {answer.answer}
        </ReactMarkdown>
      </div>

      {/* Sources */}
      {answer.sources.length > 0 && (
        <div className="doc-sources">
          <div className="doc-sources-label">Sources</div>
          <div className="doc-sources-list">
            {answer.sources.map((source, i) => (
              <div key={source.chunk_id} className="doc-source-row">
                <span className="doc-source-num">[{i + 1}]</span>
                <div className="doc-source-info">
                  <span className="doc-source-title">{source.title}</span>
                  <span className="doc-source-score">
                    {Math.round(source.score * 100)}% match
                  </span>
                </div>
                <p className="doc-source-snippet">{source.snippet}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </article>
  );
}