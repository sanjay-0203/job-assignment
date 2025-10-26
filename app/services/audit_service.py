from typing import List
import json
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from .models import RiskFinding, Citation
from .database import database
from .config import settings

class AuditService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=0,
            openai_api_key=settings.LLM_API_KEY
        )
        
        self.audit_prompt = ChatPromptTemplate.from_template("""
        Analyze the contract text for potentially risky clauses. Look for:
        1. Auto-renewal with less than 30 days notice
        2. Unlimited liability
        3. Broad or one-sided indemnification
        4. Unreasonable termination clauses
        5. Vague or missing payment terms
        6. Unclear confidentiality obligations
        7. Missing or weak governing law
        8. Unfavorable dispute resolution

        For each finding, indicate:
        - Severity (low/medium/high/critical)
        - Description of the risk
        - Clause type
        - Evidence (exact text span with location)

        Contract text:
        {text}

        Return findings in JSON format as a list of objects with fields:
        - severity
        - description
        - clause_type
        - evidence (object with document_id, page, char_start, char_end, text)

        Return ONLY valid JSON, no other text.
        """)
    
    async def audit_document(self, document_id: str) -> List[RiskFinding]:
        # Get document text from database
        query = "SELECT content FROM documents WHERE id = :id"
        result = await database.fetch_one(query, values={"id": document_id})
        if not result:
            raise ValueError(f"Document {document_id} not found")
        
        text = result["content"]
        
        # Run risk analysis
        messages = self.audit_prompt.format_messages(text=text)
        response = self.llm.predict_messages(messages)
        
        try:
            findings = json.loads(response.content)
            return [RiskFinding(**finding) for finding in findings]
        except Exception as e:
            raise ValueError(f"Failed to analyze risks: {str(e)}")