# LLM Prompts Used in Contract Intelligence API

## Field Extraction

Used for structured field extraction from contract text.

```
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
```

Rationale:
- Structured output format enforces consistent parsing
- Clear field definitions reduce ambiguity
- JSON format enables direct object mapping
- Covers all required contract fields

## Question Answering

Used for answering questions about contract content.

```
Answer the following question about the contract(s) based only on the provided context.
Include specific citations to support your answer.

Context:
{context}

Question: {question}

Return your response in JSON format with two fields:
- answer: Your answer to the question
- citations: List of citations, each with document_id, page, char_start, char_end, and text

Return ONLY valid JSON, no other text.
```

Rationale:
- Enforces grounding in provided context
- Requires specific citations
- JSON format ensures consistent structure
- Character-level citations enable highlighting

## Risk Analysis

Used for detecting risky contract clauses.

```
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
```

Rationale:
- Comprehensive risk categories
- Clear severity levels
- Evidence-based findings
- Structured output for processing