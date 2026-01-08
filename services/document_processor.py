import os
from typing import List, Dict
from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from supabase import create_client, Client
import config

class DocumentProcessor:
    def __init__(self):
        self.supabase: Client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def extract_text_from_pdf(self, file_path: str) -> str:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()

    def extract_text_from_txt(self, file_path: str) -> str:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()

    def extract_text(self, file_path: str, file_type: str) -> str:
        if file_type.lower() == 'pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_type.lower() in ['txt', 'text']:
            return self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def chunk_text(self, text: str) -> List[str]:
        return self.text_splitter.split_text(text)

    def upload_document(self, file_path: str, filename: str, file_type: str) -> Dict:
        try:
            content = self.extract_text(file_path, file_type)

            result = self.supabase.table('documents').insert({
                'filename': filename,
                'file_type': file_type,
                'content': content,
                'metadata': {}
            }).execute()

            if result.data:
                document_id = result.data[0]['id']
                chunks = self.chunk_text(content)

                return {
                    'success': True,
                    'document_id': document_id,
                    'filename': filename,
                    'chunks': chunks,
                    'num_chunks': len(chunks)
                }
            else:
                return {'success': False, 'error': 'Failed to insert document'}

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_document(self, document_id: str) -> Dict:
        try:
            result = self.supabase.table('documents').select('*').eq('id', document_id).maybeSingle().execute()
            if result.data:
                return {'success': True, 'document': result.data}
            else:
                return {'success': False, 'error': 'Document not found'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def list_documents(self) -> Dict:
        try:
            result = self.supabase.table('documents').select('id, filename, file_type, uploaded_at').execute()
            return {'success': True, 'documents': result.data}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def delete_document(self, document_id: str) -> Dict:
        try:
            self.supabase.table('documents').delete().eq('id', document_id).execute()
            return {'success': True, 'message': 'Document deleted'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
