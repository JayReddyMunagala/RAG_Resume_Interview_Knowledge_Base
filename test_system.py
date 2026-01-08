import requests
import json
import os

BASE_URL = "http://localhost:5000"

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def test_health():
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/api/health")
    result = response.json()
    print(json.dumps(result, indent=2))
    return result.get('openai_configured', False)

def test_upload_document(file_path):
    print_section("2. Upload Document")

    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        print("Please create a sample resume or document file first.")
        return None

    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{BASE_URL}/api/upload", files=files)

    result = response.json()
    print(json.dumps(result, indent=2))

    if result.get('success'):
        print(f"\n✓ Document uploaded successfully!")
        print(f"  - Document ID: {result.get('document_id')}")
        print(f"  - Chunks created: {result.get('num_chunks')}")
        return result.get('document_id')
    else:
        print(f"\n❌ Upload failed: {result.get('error')}")
        return None

def test_list_documents():
    print_section("3. List Documents")
    response = requests.get(f"{BASE_URL}/api/documents")
    result = response.json()

    if result.get('success'):
        documents = result.get('documents', [])
        print(f"Total documents: {len(documents)}\n")
        for doc in documents:
            print(f"  - {doc['filename']} ({doc['file_type']}) - {doc['id']}")
    else:
        print(f"❌ Error: {result.get('error')}")

    return result

def test_ask_questions():
    print_section("4. Ask Questions")

    questions = [
        "What is my name?",
        "What are my technical skills?",
        "What is my work experience?",
        "What programming languages do I know?",
        "Tell me about something not in the documents"
    ]

    results = []

    for i, question in enumerate(questions, 1):
        print(f"\n--- Question {i} ---")
        print(f"Q: {question}")

        response = requests.post(
            f"{BASE_URL}/api/ask",
            json={"question": question}
        )

        result = response.json()

        if result.get('success'):
            print(f"\nA: {result.get('answer')}")
            print(f"\n📊 Metadata:")
            print(f"  - Found in KB: {result.get('found_in_kb')}")
            print(f"  - Chunks retrieved: {result.get('num_chunks_retrieved')}")

            sources = result.get('sources', [])
            if sources:
                print(f"\n📚 Sources ({len(sources)}):")
                for idx, source in enumerate(sources[:2], 1):
                    print(f"\n  Source {idx} (Similarity: {source['similarity']:.2%})")
                    print(f"  {source['content'][:150]}...")

            results.append({
                'question': question,
                'found': result.get('found_in_kb'),
                'chunks': result.get('num_chunks_retrieved')
            })
        else:
            print(f"❌ Error: {result.get('error')}")

        print("\n" + "-"*70)

    return results

def test_load_sample_questions():
    print_section("5. Load Sample Evaluation Questions")
    response = requests.post(f"{BASE_URL}/api/evaluation/load-sample")
    result = response.json()
    print(json.dumps(result, indent=2))
    return result.get('success')

def test_run_evaluation():
    print_section("6. Run Full Evaluation")
    print("⏳ Running evaluation... This may take a minute...\n")

    response = requests.post(f"{BASE_URL}/api/evaluation/run")
    result = response.json()

    if result.get('success'):
        print(f"✓ Evaluation Complete!\n")
        print(f"📊 Summary:")
        print(f"  - Total Questions: {result.get('total_questions')}")
        print(f"  - Hit Count: {result.get('hit_count')}")
        print(f"  - Overall Hit Rate: {result.get('overall_hit_rate')}%")

        print(f"\n📝 Sample Results (first 5):")
        for i, r in enumerate(result.get('results', [])[:5], 1):
            status = "✓ HIT" if r['hit_rate'] else "✗ MISS"
            print(f"\n  {i}. {status}")
            print(f"     Q: {r['question']}")
            print(f"     A: {r['answer'][:100]}...")
    else:
        print(f"❌ Error: {result.get('error')}")

    return result

def test_get_report():
    print_section("7. Generate Hit-Rate Report")
    response = requests.get(f"{BASE_URL}/api/evaluation/report")
    report = response.text
    print(report)
    return report

def run_all_tests(sample_file=None):
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "RAG KNOWLEDGE BASE - SYSTEM TEST" + " "*21 + "║")
    print("╚" + "="*68 + "╝")

    openai_configured = test_health()

    if not openai_configured:
        print("\n⚠️  WARNING: OpenAI API key not configured!")
        print("Please add OPENAI_API_KEY to your .env file")
        return

    if sample_file:
        doc_id = test_upload_document(sample_file)

    test_list_documents()

    qa_results = test_ask_questions()

    test_load_sample_questions()

    eval_results = test_run_evaluation()

    test_get_report()

    print_section("Test Summary")
    print("✓ All tests completed!")
    print("\nNext steps:")
    print("  1. Upload more documents through the web interface")
    print("  2. Try asking different questions")
    print("  3. Review the evaluation results")
    print("  4. Adjust parameters in config.py as needed")
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    import sys

    print("\n📝 RAG Knowledge Base - Test Script")
    print("\nMake sure the Flask app is running (python app.py)")
    print("Then run this script with an optional sample document:\n")
    print("  python test_system.py [path/to/sample/document.pdf]\n")

    sample_file = sys.argv[1] if len(sys.argv) > 1 else None

    if sample_file and not os.path.exists(sample_file):
        print(f"❌ File not found: {sample_file}")
        sys.exit(1)

    try:
        run_all_tests(sample_file)
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the Flask app")
        print("Make sure the app is running: python app.py")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(0)
