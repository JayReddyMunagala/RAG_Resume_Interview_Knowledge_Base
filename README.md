# RAG Knowledge Base - Resume & Interview Assistant

A Retrieval-Augmented Generation (RAG) chatbot that answers questions using your own documents (resume, job descriptions, interview notes) by retrieving relevant text chunks and generating grounded answers with source citations.

## Features
- Upload PDF and TXT documents
- Automatic chunking with overlap
- OpenAI embeddings for semantic search
- Supabase + pgvector for vector storage and similarity search
- Top-k retrieval per question with source citations and similarity scores
- Guardrails: returns “not in knowledge base” when relevant context is not found
- Evaluation workflow: load sample questions, run evaluation, and generate hit-rate reports
- Web interface for chat and document management

## Tech Stack
- Backend: Python, Flask
- RAG: LangChain
- LLM & Embeddings: OpenAI (GPT-3.5-turbo, text-embedding-3-small)
- Vector Database: Supabase + pgvector
- Document Processing: PyPDF2, LangChain text splitters
- Frontend: HTML, CSS, JavaScript

## Run Locally

### Requirements
- Python 3.10+

### Setup
```bash
pip install -r requirements.txt
```
### Environment Variables
Create a .env file (or update the existing one) with:
```bash
OPENAI_API_KEY=your_openai_api_key_here
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
````
Start the App
````bash
python app.py
````
Open: http://localhost:5000

### Usage
Upload Documents

Choose a PDF/TXT file

Click Upload & Process

The system extracts text, chunks it, creates embeddings, and stores chunks in Supabase

### Ask Questions
Enter a question in the chat UI

The system retrieves the top-k most similar chunks

It generates an answer using the retrieved context

The response includes sources with similarity scores

### Evaluation
Load sample questions to insert a test set

Run evaluation to test retrieval + response behavior

View hit-rate report for summary and per-question results

#### API Endpoints
### Documents
POST /api/upload — Upload and process a document

GET /api/documents — List documents

GET /api/documents/<id> — Document details

DELETE /api/documents/<id> — Delete a document

### Question Answering
POST /api/ask — Ask a question
```json
{
  "question": "What are my technical skills?",
  "top_k": 5
}
```
### Evaluation
POST /api/evaluation/add-question — Add a test question

GET /api/evaluation/questions — List test questions

POST /api/evaluation/load-sample — Load sample questions

POST /api/evaluation/run — Run evaluation

GET /api/evaluation/report — Hit-rate report

### Health Check
GET /api/health — Service status

### Configuration
Update config.py to tune retrieval behavior:

````python
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_CHUNKS = 5
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-3.5-turbo"
````
### Project Structure
````arduino
.
├── app.py
├── config.py
├── requirements.txt
├── .env
├── services/
│   ├── document_processor.py
│   ├── embedding_service.py
│   ├── rag_service.py
│   └── evaluation_service.py
├── templates/
│   └── index.html
└── uploads/
