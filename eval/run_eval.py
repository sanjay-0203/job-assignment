#!/usr/bin/env python3
"""
Contract Intelligence API Evaluation Script
"""
import json
import httpx
import asyncio
from pathlib import Path
from typing import List, Dict, Tuple

class Evaluator:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url)
        self.eval_data = self._load_eval_data()
    
    def _load_eval_data(self) -> Dict:
        """Load evaluation dataset"""
        with open(Path(__file__).parent / "eval_data.json") as f:
            return json.load(f)
    
    async def evaluate_extraction(self) -> Tuple[float, List[Dict]]:
        """Evaluate field extraction accuracy"""
        total_fields = 0
        correct_fields = 0
        errors = []
        
        for test_case in self.eval_data["extraction"]:
            doc_id = test_case["document_id"]
            expected = test_case["expected"]
            
            try:
                response = await self.client.post(f"/extract/{doc_id}")
                result = response.json()
                
                for field, value in expected.items():
                    total_fields += 1
                    if result.get(field) == value:
                        correct_fields += 1
                    else:
                        errors.append({
                            "doc_id": doc_id,
                            "field": field,
                            "expected": value,
                            "got": result.get(field)
                        })
            
            except Exception as e:
                errors.append({
                    "doc_id": doc_id,
                    "error": str(e)
                })
        
        accuracy = correct_fields / total_fields if total_fields > 0 else 0
        return accuracy, errors
    
    async def evaluate_qa(self) -> Tuple[float, List[Dict]]:
        """Evaluate question answering accuracy"""
        total_questions = 0
        correct_answers = 0
        errors = []
        
        for test_case in self.eval_data["qa"]:
            question = test_case["question"]
            expected = test_case["expected"]
            doc_ids = test_case["document_ids"]
            
            try:
                response = await self.client.post("/ask", json={
                    "question": question,
                    "document_ids": doc_ids
                })
                result = response.json()
                
                total_questions += 1
                if self._compare_answers(result["answer"], expected):
                    correct_answers += 1
                else:
                    errors.append({
                        "question": question,
                        "expected": expected,
                        "got": result["answer"]
                    })
            
            except Exception as e:
                errors.append({
                    "question": question,
                    "error": str(e)
                })
        
        accuracy = correct_answers / total_questions if total_questions > 0 else 0
        return accuracy, errors
    
    async def evaluate_audit(self) -> Tuple[float, List[Dict]]:
        """Evaluate risk detection accuracy"""
        total_risks = 0
        detected_risks = 0
        errors = []
        
        for test_case in self.eval_data["audit"]:
            doc_id = test_case["document_id"]
            expected_risks = test_case["expected_risks"]
            
            try:
                response = await self.client.post(f"/audit/{doc_id}")
                result = response.json()
                
                for risk in expected_risks:
                    total_risks += 1
                    if self._risk_was_detected(risk, result):
                        detected_risks += 1
                    else:
                        errors.append({
                            "doc_id": doc_id,
                            "missed_risk": risk
                        })
            
            except Exception as e:
                errors.append({
                    "doc_id": doc_id,
                    "error": str(e)
                })
        
        accuracy = detected_risks / total_risks if total_risks > 0 else 0
        return accuracy, errors
    
    def _compare_answers(self, answer: str, expected: str) -> bool:
        """Compare answer similarity using basic string matching"""
        # TODO: Implement more sophisticated answer comparison
        return answer.lower().strip() == expected.lower().strip()
    
    def _risk_was_detected(self, expected_risk: Dict, detected_risks: List[Dict]) -> bool:
        """Check if an expected risk was detected"""
        return any(
            risk["severity"] == expected_risk["severity"] and
            risk["clause_type"] == expected_risk["clause_type"]
            for risk in detected_risks
        )
    
    async def run_all_evaluations(self):
        """Run all evaluations and print results"""
        print("Running evaluations...")
        
        # Field extraction
        extraction_accuracy, extraction_errors = await self.evaluate_extraction()
        print(f"\nField Extraction Accuracy: {extraction_accuracy:.2%}")
        if extraction_errors:
            print(f"Errors: {json.dumps(extraction_errors, indent=2)}")
        
        # Question answering
        qa_accuracy, qa_errors = await self.evaluate_qa()
        print(f"\nQuestion Answering Accuracy: {qa_accuracy:.2%}")
        if qa_errors:
            print(f"Errors: {json.dumps(qa_errors, indent=2)}")
        
        # Risk detection
        audit_accuracy, audit_errors = await self.evaluate_audit()
        print(f"\nRisk Detection Accuracy: {audit_accuracy:.2%}")
        if audit_errors:
            print(f"Errors: {json.dumps(audit_errors, indent=2)}")
        
        # Overall score
        overall_score = (extraction_accuracy + qa_accuracy + audit_accuracy) / 3
        print(f"\nOverall Score: {overall_score:.2%}")
        
        # Write summary
        with open("eval/results_summary.txt", "w") as f:
            f.write(f"Overall Score: {overall_score:.2%}")

async def main():
    evaluator = Evaluator()
    await evaluator.run_all_evaluations()

if __name__ == "__main__":
    asyncio.run(main())