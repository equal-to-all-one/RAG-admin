from dataclasses import dataclass
from typing import List

from django.conf import settings
from django.db import connection

from application.knowledge_base.embeddings import (
    get_embedding_provider,
    validate_embedding_dimensions,
    validate_storage_dimension,
)


@dataclass
class RetrievalResult:
    chunk_id: int
    document_id: int
    document_file_name: str
    knowledge_base_id: int
    content: str
    page_no: int | None
    chunk_index: int
    distance: float
    score: float


def _vector_literal(vector: List[float]) -> str:
    return "[" + ",".join(str(value) for value in vector) + "]"


def _score_from_cosine_distance(distance: float) -> float:
    return round(max(0.0, min(1.0, 1.0 - distance)), 6)


def search_knowledge_base_chunks(knowledge_base_id: int, query: str, top_k: int) -> List[RetrievalResult]:
    provider = get_embedding_provider()
    storage_dimension = getattr(settings, "EMBEDDING_VECTOR_STORAGE_DIMENSION", 1024)

    # Query vectors must match both the provider contract and the fixed pgvector column dimension.
    validate_storage_dimension(settings.EMBEDDING_DIMENSION, storage_dimension)
    vectors = provider.embed_texts([query])
    validate_embedding_dimensions(vectors, settings.EMBEDDING_DIMENSION)
    query_vector = _vector_literal(vectors[0])

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT
                chunk.id,
                chunk.document_id,
                document.file_name,
                document.knowledge_base_id,
                chunk.content,
                chunk.page_no,
                chunk.chunk_index,
                chunk.embedding_vector <=> %s::vector AS distance
            FROM knowledge_base_chunk AS chunk
            INNER JOIN knowledge_base_document AS document ON document.id = chunk.document_id
            WHERE document.knowledge_base_id = %s
              AND chunk.embedding_status = 'completed'
              AND chunk.embedding_vector IS NOT NULL
            ORDER BY distance ASC, chunk.id ASC
            LIMIT %s
            """,
            [query_vector, knowledge_base_id, top_k],
        )
        rows = cursor.fetchall()

    return [
        RetrievalResult(
            chunk_id=row[0],
            document_id=row[1],
            document_file_name=row[2],
            knowledge_base_id=row[3],
            content=row[4],
            page_no=row[5],
            chunk_index=row[6],
            distance=round(float(row[7]), 6),
            score=_score_from_cosine_distance(float(row[7])),
        )
        for row in rows
    ]
