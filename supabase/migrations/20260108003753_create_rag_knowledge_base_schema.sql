/*
  # RAG Knowledge Base Schema

  1. Extensions
    - Enable pgvector extension for vector similarity search

  2. New Tables
    - `documents`
      - `id` (uuid, primary key)
      - `filename` (text) - original document filename
      - `file_type` (text) - PDF or TXT
      - `content` (text) - full document content
      - `uploaded_at` (timestamptz) - upload timestamp
      - `metadata` (jsonb) - additional document metadata
    
    - `document_chunks`
      - `id` (uuid, primary key)
      - `document_id` (uuid, foreign key) - reference to parent document
      - `chunk_index` (integer) - order of chunk in document
      - `content` (text) - chunk text content
      - `embedding` (vector(1536)) - vector embedding for the chunk
      - `metadata` (jsonb) - chunk-level metadata
      - `created_at` (timestamptz) - creation timestamp
    
    - `evaluation_questions`
      - `id` (uuid, primary key)
      - `question` (text) - test question
      - `expected_answer` (text) - expected answer or reference
      - `relevant_doc_ids` (text[]) - array of relevant document IDs
      - `created_at` (timestamptz)
    
    - `evaluation_results`
      - `id` (uuid, primary key)
      - `question_id` (uuid, foreign key)
      - `retrieved_chunks` (jsonb) - chunks retrieved for the question
      - `answer` (text) - generated answer
      - `hit_rate` (boolean) - whether relevant chunks were retrieved
      - `evaluated_at` (timestamptz)

  3. Security
    - Enable RLS on all tables
    - Add policies for authenticated users to manage their own data

  4. Indexes
    - Create vector similarity index on embeddings
    - Create indexes on foreign keys and commonly queried fields
*/

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create documents table
CREATE TABLE IF NOT EXISTS documents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  filename text NOT NULL,
  file_type text NOT NULL,
  content text NOT NULL,
  uploaded_at timestamptz DEFAULT now(),
  metadata jsonb DEFAULT '{}'::jsonb
);

-- Create document_chunks table
CREATE TABLE IF NOT EXISTS document_chunks (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id uuid NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  chunk_index integer NOT NULL,
  content text NOT NULL,
  embedding vector(1536),
  metadata jsonb DEFAULT '{}'::jsonb,
  created_at timestamptz DEFAULT now()
);

-- Create evaluation_questions table
CREATE TABLE IF NOT EXISTS evaluation_questions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  question text NOT NULL,
  expected_answer text,
  relevant_doc_ids text[] DEFAULT ARRAY[]::text[],
  created_at timestamptz DEFAULT now()
);

-- Create evaluation_results table
CREATE TABLE IF NOT EXISTS evaluation_results (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  question_id uuid REFERENCES evaluation_questions(id) ON DELETE CASCADE,
  retrieved_chunks jsonb DEFAULT '[]'::jsonb,
  answer text,
  hit_rate boolean DEFAULT false,
  evaluated_at timestamptz DEFAULT now()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_document_chunks_document_id ON document_chunks(document_id);
CREATE INDEX IF NOT EXISTS idx_document_chunks_embedding ON document_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
CREATE INDEX IF NOT EXISTS idx_evaluation_results_question_id ON evaluation_results(question_id);

-- Enable Row Level Security
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE document_chunks ENABLE ROW LEVEL SECURITY;
ALTER TABLE evaluation_questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE evaluation_results ENABLE ROW LEVEL SECURITY;

-- Create RLS policies for documents (public access for this demo)
CREATE POLICY "Anyone can view documents"
  ON documents FOR SELECT
  TO anon, authenticated
  USING (true);

CREATE POLICY "Anyone can insert documents"
  ON documents FOR INSERT
  TO anon, authenticated
  WITH CHECK (true);

CREATE POLICY "Anyone can delete documents"
  ON documents FOR DELETE
  TO anon, authenticated
  USING (true);

-- Create RLS policies for document_chunks
CREATE POLICY "Anyone can view chunks"
  ON document_chunks FOR SELECT
  TO anon, authenticated
  USING (true);

CREATE POLICY "Anyone can insert chunks"
  ON document_chunks FOR INSERT
  TO anon, authenticated
  WITH CHECK (true);

CREATE POLICY "Anyone can delete chunks"
  ON document_chunks FOR DELETE
  TO anon, authenticated
  USING (true);

-- Create RLS policies for evaluation_questions
CREATE POLICY "Anyone can view evaluation questions"
  ON evaluation_questions FOR SELECT
  TO anon, authenticated
  USING (true);

CREATE POLICY "Anyone can insert evaluation questions"
  ON evaluation_questions FOR INSERT
  TO anon, authenticated
  WITH CHECK (true);

-- Create RLS policies for evaluation_results
CREATE POLICY "Anyone can view evaluation results"
  ON evaluation_results FOR SELECT
  TO anon, authenticated
  USING (true);

CREATE POLICY "Anyone can insert evaluation results"
  ON evaluation_results FOR INSERT
  TO anon, authenticated
  WITH CHECK (true);
