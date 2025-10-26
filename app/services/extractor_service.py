from typing import Dict, List, Optional
from datetime import datetime
from .models import ContractFields, Signatory, LiabilityCap
from .database import database
import json
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .config import settings

class ExtractorService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=0,
            openai_api_key=settings.LLM_API_KEY
        )
        
        self.extract_prompt = ChatPromptTemplate.from_template("""
        Extract the following fields from the contract text. Return the results in JSON format:
        - parties: List of party names
        - effective_date: Start date of contract
        - term: Duration of contract
        - governing_law: Governing law/jurisdiction
        - payment_terms: Payment terms and conditions
        - termination: Termination clauses
        - auto_renewal: Whether contract auto-renews (true/false)
        - confidentiality: Confidentiality terms
        - indemnity: Indemnification clauses
        - liability_cap: Liability cap amount and currency
        - signatories: List of signatories with name and title

        Contract text:
        {text}

        Return ONLY valid JSON, no other text.
        """)
    
    async def extract_fields(self, document_id: str) -> ContractFields:
        # Get document text from database
        query = "SELECT content FROM documents WHERE id = :id"
        result = await database.fetch_one(query, values={"id": document_id})
        if not result:
            raise ValueError(f"Document {document_id} not found")
        
        text = result["content"]
        
        # Extract fields using LLM
        messages = self.extract_prompt.format_messages(text=text)
        response = self.llm.predict_messages(messages)
        
        # Parse JSON response
        try:
            fields = json.loads(response.content)
            
            # Convert to proper types
            if "effective_date" in fields and fields["effective_date"]:
                fields["effective_date"] = datetime.fromisoformat(fields["effective_date"])
            
            if "liability_cap" in fields and fields["liability_cap"]:
                fields["liability_cap"] = LiabilityCap(**fields["liability_cap"])
            
            if "signatories" in fields:
                fields["signatories"] = [Signatory(**s) for s in fields["signatories"]]
            
            return ContractFields(**fields)
            
        except json.JSONDecodeError:
            raise ValueError("Failed to parse LLM response as JSON")
        except Exception as e:
            raise ValueError(f"Failed to extract fields: {str(e)}")