from app.services.embeddings import EmbeddingService, cosine_similarity


def test_local_embeddings_are_deterministic() -> None:
    service = EmbeddingService(type("Settings", (), {"openai_api_key": None})())

    first = service._local_embedding("pricing decision")
    second = service._local_embedding("pricing decision")

    assert first == second
    assert cosine_similarity(first, second) > 0.99
