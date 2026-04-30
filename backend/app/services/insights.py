from collections import Counter, defaultdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chunk, Insight


async def refresh_insights(session: AsyncSession) -> list[Insight]:
    rows = await session.execute(select(Chunk).limit(500))
    chunks = list(rows.scalars().all())
    if not chunks:
        return []

    category_terms = {
        "support": {"bug", "issue", "blocked", "complaint", "ticket", "support"},
        "decision": {"decided", "decision", "approved", "pricing", "launched", "deadline"},
        "conflict": {"conflict", "changed", "deprecated", "reversed", "inconsistent"},
    }
    matches: dict[str, list[Chunk]] = defaultdict(list)
    for chunk in chunks:
        lower = chunk.text.lower()
        for category, terms in category_terms.items():
            if any(term in lower for term in terms):
                matches[category].append(chunk)

    insights: list[Insight] = []
    for category, matched_chunks in matches.items():
        words = Counter(
            word.strip(".,:;!?").lower()
            for chunk in matched_chunks
            for word in chunk.text.split()
            if len(word) > 4
        )
        common = ", ".join(word for word, _ in words.most_common(5))
        title = {
            "support": "Frequent support themes detected",
            "decision": "Repeated decision language detected",
            "conflict": "Potential conflicting information detected",
        }[category]
        insight = Insight(
            category=category,
            title=title,
            summary=f"{len(matched_chunks)} chunks mention {category} signals. Common terms: {common}.",
            source_document_ids=list({str(chunk.document_id) for chunk in matched_chunks}),
            confidence=min(95, 55 + len(matched_chunks) * 8),
        )
        session.add(insight)
        insights.append(insight)
    await session.commit()
    for insight in insights:
        await session.refresh(insight)
    return insights
