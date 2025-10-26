from typing import List, AsyncGenerator
import json
from langchain.vectorstores import PGVector
from langchain.embeddings import OpenAIEmbeddings
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import RetrievalQA
from .models import Answer, Citation
from .config import settings

class QAService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.LLM_API_KEY)
        self.vectorstore = PGVector(
            connection_string=settings.VECTOR_DB_URL,
            embedding_function=self.embeddings,
            collection_name="contract_chunks"
        )
        
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=0,
            openai_api_key=settings.LLM_API_KEY
        )
        
        self.qa_prompt = ChatPromptTemplate.from_template("""
        Answer the following question about the contract(s) based only on the provided context.
        Include specific citations to support your answer.

        Context:
        {context}

        Question: {question}

        Return your response in JSON format with two fields:
        - answer: Your answer to the question
        - citations: List of citations, each with document_id, page, char_start, char_end, and text

        Return ONLY valid JSON, no other text.
        """)
    
    async def answer_question(self, question: str, document_ids: List[str]) -> Answer:
        # Create filter for specific documents
        filter_dict = {"doc_id": {"$in": document_ids}} if document_ids else None
        
        # Get relevant chunks
        docs = self.vectorstore.similarity_search(
            question,
            k=5,
            filter=filter_dict
        )
        
        # Format context
        context = "\n\n".join([d.page_content for d in docs])
        
        # Generate answer with citations
        messages = self.qa_prompt.format_messages(
            context=context,
            question=question
        )
        response = self.llm.predict_messages(messages)
        
        try:
            result = json.loads(response.content)
            return Answer(**result)
        except Exception as e:
            raise ValueError(f"Failed to generate answer: {str(e)}")
    
    async def stream_answer(self, question: str, document_ids: List[str]) -> AsyncGenerator[str, None]:
        # Create filter for specific documents
        filter_dict = {"doc_id": {"$in": document_ids}} if document_ids else None
        
        # Get relevant chunks
        docs = self.vectorstore.similarity_search(
            question,
            k=5,
            filter=filter_dict
        )
        
        # Format context
        context = "\n\n".join([d.page_content for d in docs])
        
        # Generate streaming response
        messages = self.qa_prompt.format_messages(
            context=context,
            question=question
        )
        
        async for chunk in self.llm.astream(messages):
            if chunk.content:
                yield f"data: {chunk.content}\n\n"