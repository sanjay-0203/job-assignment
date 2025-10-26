from typing import List, Optional, Dict
import uuid
import asyncio
from datetime import datetime
from pathlib import Path
import aiofiles
import PyPDF2
from pdf2image import convert_from_path
import pytesseract
from ..models import Document, ContractFields, Answer, Citation, RiskFinding
from .database import database
from .config import settings
import langchain
from langchain.vectorstores import PGVector
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.chat_models import ChatOpenAI
from langchain.chains import RetrievalQA

class PDFService:
    async def process_document(self, file) -> str:
        # Generate unique document ID
        doc_id = str(uuid.uuid4())
        
        # Save PDF to storage
        file_path = Path(settings.STORAGE_PATH) / f"{doc_id}.pdf"
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Extract text from PDF
        text = await self._extract_text(file_path)
        
        # Store in database
        document = Document(
            id=doc_id,
            filename=file.filename,
            content=text,
            metadata={},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        query = """
        INSERT INTO documents (id, filename, content, metadata, created_at, updated_at)
        VALUES (:id, :filename, :content, :metadata, :created_at, :updated_at)
        """
        await database.execute(query, values=document.dict())
        
        # Index for vector search
        await self._index_document(doc_id, text)
        
        return doc_id
    
    async def _extract_text(self, file_path: Path) -> str:
        # Try PyPDF2 first
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                if text.strip():
                    return text
        except Exception:
            pass
        
        # Fallback to OCR if needed
        try:
            images = convert_from_path(file_path)
            text = ""
            for image in images:
                text += pytesseract.image_to_string(image) + "\n"
            return text
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    async def _index_document(self, doc_id: str, text: str):
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = text_splitter.split_text(text)
        
        # Create embeddings and store in vector database
        embeddings = OpenAIEmbeddings(openai_api_key=settings.LLM_API_KEY)
        vectorstore = PGVector(
            connection_string=settings.VECTOR_DB_URL,
            embedding_function=embeddings,
            collection_name="contract_chunks"
        )
        
        # Add chunks to vector store with metadata
        texts_with_metadata = [
            {"text": chunk, "doc_id": doc_id, "chunk_index": i}
            for i, chunk in enumerate(chunks)
        ]
        vectorstore.add_texts(
            texts=[d["text"] for d in texts_with_metadata],
            metadatas=texts_with_metadata
        )