#!/usr/bin/env python3
"""
System Test for Contract Intelligence API
"""
import os
import asyncio
import httpx
import json
from pathlib import Path
from typing import Dict, List

class SystemTest:
    def __init__(self, base_url: str = "http://localhost:8000"):
        # Update base URL for Docker environment
        if os.environ.get("DOCKER_ENV"):
            self.base_url = "http://api:8000"
        else:
            self.base_url = base_url
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
        self.test_files = self._setup_test_files()
        self.document_ids = []
    
    def _setup_test_files(self) -> List[Path]:
        """Create test PDF files"""
        test_dir = Path("tests/data")
        test_dir.mkdir(parents=True, exist_ok=True)
        
        # Sample NDA content
        nda_content = """
        MUTUAL NON-DISCLOSURE AGREEMENT

        This Agreement is made between Acme Corp and XYZ Inc, effective as of January 1, 2025.

        1. CONFIDENTIALITY
        All information shared shall be kept confidential for a period of 5 years after termination.

        2. TERM
        This agreement shall remain in effect for 2 years from the effective date.

        3. TERMINATION
        Either party may terminate with 30 days written notice.

        4. AUTO-RENEWAL
        This agreement shall automatically renew for successive 1-year periods unless terminated.

        5. GOVERNING LAW
        This agreement shall be governed by the laws of California.

        6. LIABILITY
        Maximum liability shall not exceed $1,000,000 USD.

        7. INDEMNIFICATION
        Standard mutual indemnification applies.

        IN WITNESS WHEREOF:

        ACME CORP
        By: John Smith
        Title: CEO
        Date: 2025-01-01

        XYZ INC
        By: Jane Doe
        Title: CTO
        Date: 2025-01-01
        """
        
        nda_path = test_dir / "test_nda.pdf"
        with open(nda_path, "w") as f:
            f.write(nda_content)
        
        return [nda_path]
    
    async def test_health(self) -> bool:
        """Test health check endpoint"""
        try:
            response = await self.client.get("/healthz")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            print("✅ Health check passed")
            return True
        except Exception as e:
            print(f"❌ Health check failed: {str(e)}")
            return False
    
    async def test_ingest(self) -> bool:
        """Test document ingestion"""
        try:
            for file_path in self.test_files:
                files = {"files": open(file_path, "rb")}
                response = await self.client.post("/ingest", files=files)
                assert response.status_code == 200
                doc_ids = response.json()
                assert len(doc_ids) == 1
                self.document_ids.extend(doc_ids)
            print("✅ Document ingestion passed")
            return True
        except Exception as e:
            print(f"❌ Document ingestion failed: {str(e)}")
            return False
    
    async def test_extract(self) -> bool:
        """Test field extraction"""
        try:
            for doc_id in self.document_ids:
                response = await self.client.post(f"/extract/{doc_id}")
                assert response.status_code == 200
                fields = response.json()
                
                # Validate required fields
                assert "parties" in fields
                assert "effective_date" in fields
                assert "term" in fields
                assert len(fields["parties"]) == 2
                print(f"✅ Field extraction passed for {doc_id}")
            return True
        except Exception as e:
            print(f"❌ Field extraction failed: {str(e)}")
            return False
    
    async def test_qa(self) -> bool:
        """Test question answering"""
        try:
            test_questions = [
                "What is the confidentiality period?",
                "What is the liability cap?",
                "Who are the signatories?"
            ]
            
            for question in test_questions:
                response = await self.client.post("/ask", json={
                    "question": question,
                    "document_ids": self.document_ids
                })
                assert response.status_code == 200
                answer = response.json()
                assert "answer" in answer
                assert "citations" in answer
                assert len(answer["citations"]) > 0
                print(f"✅ QA passed for: {question}")
            return True
        except Exception as e:
            print(f"❌ QA failed: {str(e)}")
            return False
    
    async def test_streaming(self) -> bool:
        """Test streaming endpoint"""
        try:
            async with self.client.stream(
                "GET",
                "/ask/stream",
                params={
                    "question": "Summarize the agreement",
                    "document_ids": self.document_ids
                }
            ) as response:
                assert response.status_code == 200
                async for chunk in response.aiter_text():
                    assert chunk.startswith("data: ")
            print("✅ Streaming passed")
            return True
        except Exception as e:
            print(f"❌ Streaming failed: {str(e)}")
            return False
    
    async def test_audit(self) -> bool:
        """Test risk audit"""
        try:
            for doc_id in self.document_ids:
                response = await self.client.post(f"/audit/{doc_id}")
                assert response.status_code == 200
                findings = response.json()
                assert isinstance(findings, list)
                for finding in findings:
                    assert "severity" in finding
                    assert "description" in finding
                    assert "evidence" in finding
                print(f"✅ Risk audit passed for {doc_id}")
            return True
        except Exception as e:
            print(f"❌ Risk audit failed: {str(e)}")
            return False
    
    async def test_metrics(self) -> bool:
        """Test metrics endpoint"""
        try:
            response = await self.client.get("/metrics")
            assert response.status_code == 200
            assert "contract_ingest_total" in response.text
            assert "contract_extract_total" in response.text
            print("✅ Metrics check passed")
            return True
        except Exception as e:
            print(f"❌ Metrics check failed: {str(e)}")
            return False
    
    async def run_all_tests(self):
        """Run all system tests"""
        print("\n🚀 Starting system tests...\n")
        
        tests = [
            ("Health Check", self.test_health()),
            ("Document Ingestion", self.test_ingest()),
            ("Field Extraction", self.test_extract()),
            ("Question Answering", self.test_qa()),
            ("Streaming", self.test_streaming()),
            ("Risk Audit", self.test_audit()),
            ("Metrics", self.test_metrics())
        ]
        
        results = []
        for name, test in tests:
            print(f"\n📝 Running {name}...")
            success = await test
            results.append((name, success))
        
        print("\n📊 Test Results Summary:")
        passed = sum(1 for _, success in results if success)
        total = len(results)
        
        for name, success in results:
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"{status} - {name}")
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        # Write results to file
        with open("tests/results.txt", "w") as f:
            f.write(f"Test Results: {passed}/{total} passed\n\n")
            for name, success in results:
                f.write(f"{name}: {'PASS' if success else 'FAIL'}\n")

async def main():
    tester = SystemTest()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())