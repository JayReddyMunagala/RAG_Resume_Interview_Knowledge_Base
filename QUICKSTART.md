# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Add Your OpenAI API Key

Edit the `.env` file and replace `your_openai_api_key_here` with your actual OpenAI API key:

```bash
OPENAI_API_KEY=sk-...your-actual-key...
```

Get your API key from: https://platform.openai.com/api-keys

### 3. Run the Application

```bash
python app.py
```

The app will start at: http://localhost:5000

### 4. Try It Out!

1. **Upload a Document**
   - Open http://localhost:5000 in your browser
   - Click "Choose a file" and select `sample_resume.txt`
   - Click "Upload & Process"
   - Wait for processing (creates embeddings)

2. **Ask Questions**
   - Type: "What are my technical skills?"
   - Type: "What is my work experience?"
   - Type: "What projects have I worked on?"

3. **Run Evaluation**
   - Click "Load 20 Sample Questions"
   - Click "Run Full Evaluation"
   - Click "View Hit-Rate Report" to see results

### 5. Optional: Run Test Script

```bash
python test_system.py sample_resume.txt
```

This will:
- Upload the sample resume
- Ask test questions
- Run evaluation
- Generate hit-rate report

## 📊 Expected Results

With the sample resume, you should see:
- **Hit Rate**: 70-85% (depends on which questions are asked)
- **Retrieval**: Top 5 most relevant chunks per question
- **Sources**: Citations with similarity scores
- **Guardrails**: "Not in knowledge base" for unrelated questions

## 🔧 Customization

Edit `config.py` to adjust:
- `CHUNK_SIZE`: 500 (characters per chunk)
- `CHUNK_OVERLAP`: 50 (overlap between chunks)
- `TOP_K_CHUNKS`: 5 (chunks to retrieve per question)
- `EMBEDDING_MODEL`: 'text-embedding-3-small'
- `LLM_MODEL`: 'gpt-3.5-turbo'

## 🐛 Troubleshooting

**"OpenAI API key not configured"**
- Make sure you added your API key to `.env`
- Restart the Flask app after editing `.env`

**"No chunks retrieved"**
- Make sure you uploaded documents first
- Try lowering the similarity threshold in `services/rag_service.py`

**"Connection refused"**
- Make sure Flask is running: `python app.py`
- Check that you're using the correct port (5000)

## 📚 Next Steps

1. Upload your own resume, job descriptions, or interview notes
2. Customize the evaluation questions for your use case
3. Adjust parameters to optimize retrieval quality
4. Export evaluation results for analysis

## 💡 Tips

- Use clear, well-formatted documents for best results
- Ask specific questions rather than vague ones
- Check the similarity scores in sources to gauge relevance
- Review the hit-rate report to identify gaps in your knowledge base

Enjoy using your RAG-powered knowledge base! 🎉
