from typing import List, Dict
from openai import OpenAI
from supabase import create_client, Client
import config
import numpy as np

class EmbeddingService:
    def __init__(self):
        self.supabase: Client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)

    def create_embedding(self, text: str) -> List[float]:
        try:
            response = self.openai_client.embeddings.create(
                model=config.EMBEDDING_MODEL,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error creating embedding: {e}")
            return None

    def create_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        try:
            response = self.openai_client.embeddings.create(
                model=config.EMBEDDING_MODEL,
                input=texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"Error creating batch embeddings: {e}")
            return []

    def store_chunks_with_embeddings(self, document_id: str, chunks: List[str]) -> Dict:
        try:
            embeddings = self.create_embeddings_batch(chunks)

            if not embeddings or len(embeddings) != len(chunks):
                return {'success': False, 'error': 'Failed to create embeddings'}

            chunk_records = []
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                chunk_records.append({
                    'document_id': document_id,
                    'chunk_index': idx,
                    'content': chunk,
                    'embedding': embedding,
                    'metadata': {}
                })

            result = self.supabase.table('document_chunks').insert(chunk_records).execute()

            if result.data:
                return {
                    'success': True,
                    'num_chunks': len(chunk_records),
                    'chunks_stored': len(result.data)
                }
            else:
                return {'success': False, 'error': 'Failed to store chunks'}

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def similarity_search(self, query: str, top_k: int = None) -> Dict:
        if top_k is None:
            top_k = config.TOP_K_CHUNKS

        try:
            query_embedding = self.create_embedding(query)
            if not query_embedding:
                return {'success': False, 'error': 'Failed to create query embedding'}

            result = self.supabase.rpc(
                'match_document_chunks',
                {
                    'query_embedding': query_embedding,
                    'match_count': top_k
                }
            ).execute()

            if result.data:
                return {'success': True, 'chunks': result.data}
            else:
                return {'success': True, 'chunks': []}

        except Exception as e:
            print(f"Similarity search error: {e}")
            return {'success': False, 'error': str(e)}

    def get_document_chunks(self, document_id: str) -> Dict:
        try:
            result = self.supabase.table('document_chunks')\
                .select('id, chunk_index, content')\
                .eq('document_id', document_id)\
                .order('chunk_index')\
                .execute()

            return {'success': True, 'chunks': result.data}
        except Exception as e:
            return {'success': False, 'error': str(e)}
