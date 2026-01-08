from typing import List, Dict
from supabase import create_client, Client
from services.rag_service import RAGService
import config
import json
from datetime import datetime

class EvaluationService:
    def __init__(self):
        self.supabase: Client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
        self.rag_service = RAGService()

    def add_test_question(self, question: str, expected_answer: str = None, relevant_doc_ids: List[str] = None) -> Dict:
        try:
            result = self.supabase.table('evaluation_questions').insert({
                'question': question,
                'expected_answer': expected_answer,
                'relevant_doc_ids': relevant_doc_ids or []
            }).execute()

            if result.data:
                return {
                    'success': True,
                    'question_id': result.data[0]['id']
                }
            return {'success': False, 'error': 'Failed to add question'}

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_test_questions(self) -> Dict:
        try:
            result = self.supabase.table('evaluation_questions').select('*').execute()
            return {'success': True, 'questions': result.data}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def evaluate_question(self, question_id: str) -> Dict:
        try:
            question_result = self.supabase.table('evaluation_questions')\
                .select('*')\
                .eq('id', question_id)\
                .maybeSingle()\
                .execute()

            if not question_result.data:
                return {'success': False, 'error': 'Question not found'}

            question_data = question_result.data
            question = question_data['question']

            rag_result = self.rag_service.answer_question(question)

            if not rag_result['success']:
                return {'success': False, 'error': rag_result.get('error')}

            retrieved_chunks = [
                {
                    'document_id': source['document_id'],
                    'content': source['content'][:200],
                    'similarity': source['similarity']
                }
                for source in rag_result.get('sources', [])
            ]

            relevant_doc_ids = set(question_data.get('relevant_doc_ids', []))
            retrieved_doc_ids = set(chunk['document_id'] for chunk in retrieved_chunks)

            hit_rate = len(relevant_doc_ids & retrieved_doc_ids) > 0 if relevant_doc_ids else rag_result['found_in_kb']

            eval_result = self.supabase.table('evaluation_results').insert({
                'question_id': question_id,
                'retrieved_chunks': retrieved_chunks,
                'answer': rag_result['answer'],
                'hit_rate': hit_rate
            }).execute()

            return {
                'success': True,
                'question': question,
                'answer': rag_result['answer'],
                'hit_rate': hit_rate,
                'num_chunks_retrieved': len(retrieved_chunks),
                'found_in_kb': rag_result['found_in_kb']
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def run_full_evaluation(self) -> Dict:
        try:
            questions_result = self.get_test_questions()
            if not questions_result['success']:
                return questions_result

            questions = questions_result['questions']
            results = []
            hit_count = 0
            total_questions = len(questions)

            for question_data in questions:
                eval_result = self.evaluate_question(question_data['id'])
                if eval_result['success']:
                    results.append({
                        'question': eval_result['question'],
                        'answer': eval_result['answer'],
                        'hit_rate': eval_result['hit_rate'],
                        'found_in_kb': eval_result['found_in_kb']
                    })
                    if eval_result['hit_rate']:
                        hit_count += 1

            overall_hit_rate = (hit_count / total_questions * 100) if total_questions > 0 else 0

            report = {
                'success': True,
                'total_questions': total_questions,
                'questions_answered': len(results),
                'hit_count': hit_count,
                'overall_hit_rate': round(overall_hit_rate, 2),
                'results': results,
                'timestamp': datetime.now().isoformat()
            }

            return report

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def generate_hit_rate_report(self) -> str:
        eval_result = self.run_full_evaluation()

        if not eval_result['success']:
            return f"Error generating report: {eval_result.get('error')}"

        report = f"""
=================================================================
                RAG SYSTEM EVALUATION REPORT
=================================================================

Timestamp: {eval_result['timestamp']}

SUMMARY:
--------
Total Test Questions:     {eval_result['total_questions']}
Questions Evaluated:      {eval_result['questions_answered']}
Successful Hits:          {eval_result['hit_count']}
Overall Hit Rate:         {eval_result['overall_hit_rate']}%

DETAILED RESULTS:
-----------------
"""

        for i, result in enumerate(eval_result['results'], 1):
            status = "✓ HIT" if result['hit_rate'] else "✗ MISS"
            report += f"\n{i}. {status}\n"
            report += f"   Question: {result['question']}\n"
            report += f"   Answer: {result['answer'][:150]}...\n"
            report += f"   Found in KB: {result['found_in_kb']}\n"

        report += "\n=================================================================\n"

        return report

    def load_sample_questions(self) -> Dict:
        sample_questions = [
            "What is my name?",
            "What are my technical skills?",
            "What is my educational background?",
            "What work experience do I have?",
            "What projects have I worked on?",
            "What are my contact details?",
            "What certifications do I have?",
            "What programming languages do I know?",
            "What is my current role?",
            "Where did I study?",
            "What are my key achievements?",
            "What databases have I worked with?",
            "What frameworks am I familiar with?",
            "What is my career objective?",
            "What soft skills do I have?",
            "Have I worked with cloud platforms?",
            "What is my experience with Python?",
            "Do I have leadership experience?",
            "What tools have I used?",
            "What is my LinkedIn profile?"
        ]

        try:
            for question in sample_questions:
                self.add_test_question(question)

            return {
                'success': True,
                'message': f'Loaded {len(sample_questions)} sample questions'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
