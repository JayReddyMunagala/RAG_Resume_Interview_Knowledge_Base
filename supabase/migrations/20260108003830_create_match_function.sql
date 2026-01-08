/*
  # Create Vector Similarity Search Function

  1. Functions
    - `match_document_chunks` - Performs cosine similarity search on document chunks
      - Parameters:
        - `query_embedding` (vector) - the query embedding vector
        - `match_count` (int) - number of results to return (default 5)
      - Returns: Matching chunks ordered by similarity with metadata
*/

CREATE OR REPLACE FUNCTION match_document_chunks(
  query_embedding vector(1536),
  match_count int DEFAULT 5
)
RETURNS TABLE (
  id uuid,
  document_id uuid,
  content text,
  chunk_index integer,
  similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
  RETURN QUERY
  SELECT
    document_chunks.id,
    document_chunks.document_id,
    document_chunks.content,
    document_chunks.chunk_index,
    1 - (document_chunks.embedding <=> query_embedding) as similarity
  FROM document_chunks
  WHERE document_chunks.embedding IS NOT NULL
  ORDER BY document_chunks.embedding <=> query_embedding
  LIMIT match_count;
END;
$$;
