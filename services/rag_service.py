from typing import List, Dict
from openai import OpenAI
from services.embedding_service import EmbeddingService
import config

class RAGService:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)

    def retrieve_relevant_chunks(self, question: str, top_k: int = None) -> List[Dict]:
        if top_k is None:
            top_k = config.TOP_K_CHUNKS

        result = self.embedding_service.similarity_search(question, top_k)

        if result['success']:
            return result['chunks']
        return []

    def generate_answer(self, question: str, context_chunks: List[Dict]) -> Dict:
        if not context_chunks:
            return {
                'success': True,
                'answer': "I couldn't find relevant information in the knowledge base to answer your question.",
                'sources': [],
                'found_in_kb': False
            }

        context_text = "\n\n".join([
            f"[Source {i+1}]: {chunk['content']}"
            for i, chunk in enumerate(context_chunks)
        ])

        system_prompt = """You are a helpful AI assistant that answers questions based on provided context.

Rules:
1. Only use information from the provided context to answer questions
2. If the context doesn't contain relevant information, say "This information is not in the knowledge base"
3. Always cite your sources by referring to [Source N] when using information
4. Be concise and accurate
5. If you're uncertain, acknowledge it"""

        user_prompt = f"""Context from knowledge base:

{context_text}

Question: {question}

Answer the question based only on the context above. Cite your sources."""

        try:
            response = self.openai_client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )

            answer = response.choices[0].message.content

            sources = [
                {
                    'document_id': chunk['document_id'],
                    'content': chunk['content'],
                    'similarity': chunk.get('similarity', 0)
                }
                for chunk in context_chunks
            ]

            return {
                'success': True,
                'answer': answer,
                'sources': sources,
                'found_in_kb': True
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def answer_question(self, question: str, top_k: int = None) -> Dict:
        chunks = self.retrieve_relevant_chunks(question, top_k)

        if not chunks:
            return {
                'success': True,
                'question': question,
                'answer': "This information is not in the knowledge base.",
                'sources': [],
                'found_in_kb': False,
                'num_chunks_retrieved': 0
            }

        similarity_threshold = 0.5
        relevant_chunks = [c for c in chunks if c.get('similarity', 0) >= similarity_threshold]

        if not relevant_chunks:
            return {
                'success': True,
                'question': question,
                'answer': "This information is not in the knowledge base.",
                'sources': [],
                'found_in_kb': False,
                'num_chunks_retrieved': 0
            }

        result = self.generate_answer(question, relevant_chunks)

        return {
            'success': result['success'],
            'question': question,
            'answer': result.get('answer', ''),
            'sources': result.get('sources', []),
            'found_in_kb': result.get('found_in_kb', False),
            'num_chunks_retrieved': len(relevant_chunks),
            'error': result.get('error')
        }
