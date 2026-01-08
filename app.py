import os
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from services.document_processor import DocumentProcessor
from services.embedding_service import EmbeddingService
from services.rag_service import RAGService
from services.evaluation_service import EvaluationService
import config

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

doc_processor = DocumentProcessor()
embedding_service = EmbeddingService()
rag_service = RAGService()
eval_service = EvaluationService()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_document():
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file provided'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'error': 'Invalid file type. Only PDF and TXT allowed'}), 400

    try:
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        file_type = filename.rsplit('.', 1)[1].lower()

        result = doc_processor.upload_document(file_path, filename, file_type)

        if result['success']:
            embed_result = embedding_service.store_chunks_with_embeddings(
                result['document_id'],
                result['chunks']
            )

            os.remove(file_path)

            if embed_result['success']:
                return jsonify({
                    'success': True,
                    'message': 'Document uploaded and processed successfully',
                    'document_id': result['document_id'],
                    'filename': filename,
                    'num_chunks': result['num_chunks']
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f"Document uploaded but embedding failed: {embed_result.get('error')}"
                }), 500
        else:
            os.remove(file_path)
            return jsonify(result), 500

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/documents', methods=['GET'])
def list_documents():
    result = doc_processor.list_documents()
    return jsonify(result)

@app.route('/api/documents/<document_id>', methods=['GET'])
def get_document(document_id):
    result = doc_processor.get_document(document_id)
    return jsonify(result)

@app.route('/api/documents/<document_id>', methods=['DELETE'])
def delete_document(document_id):
    result = doc_processor.delete_document(document_id)
    return jsonify(result)

@app.route('/api/ask', methods=['POST'])
def ask_question():
    data = request.get_json()

    if not data or 'question' not in data:
        return jsonify({'success': False, 'error': 'No question provided'}), 400

    question = data['question']
    top_k = data.get('top_k', config.TOP_K_CHUNKS)

    result = rag_service.answer_question(question, top_k)

    return jsonify(result)

@app.route('/api/evaluation/add-question', methods=['POST'])
def add_evaluation_question():
    data = request.get_json()

    if not data or 'question' not in data:
        return jsonify({'success': False, 'error': 'No question provided'}), 400

    result = eval_service.add_test_question(
        data['question'],
        data.get('expected_answer'),
        data.get('relevant_doc_ids')
    )

    return jsonify(result)

@app.route('/api/evaluation/questions', methods=['GET'])
def get_evaluation_questions():
    result = eval_service.get_test_questions()
    return jsonify(result)

@app.route('/api/evaluation/load-sample', methods=['POST'])
def load_sample_questions():
    result = eval_service.load_sample_questions()
    return jsonify(result)

@app.route('/api/evaluation/run', methods=['POST'])
def run_evaluation():
    result = eval_service.run_full_evaluation()
    return jsonify(result)

@app.route('/api/evaluation/report', methods=['GET'])
def get_evaluation_report():
    report = eval_service.generate_hit_rate_report()
    return report, 200, {'Content-Type': 'text/plain; charset=utf-8'}

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'RAG Knowledge Base',
        'openai_configured': bool(config.OPENAI_API_KEY)
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
