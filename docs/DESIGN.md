# Contract Intelligence API Design Document

## Architecture Overview

The Contract Intelligence API is designed as a microservices-based system with the following components:

```
[Client] -> [FastAPI Service] -> [PostgreSQL + PGVector]
                             -> [Document Storage]
                             -> [LLM Service]
                             -> [Webhooks]
```

### Key Components

1. **FastAPI Service**
   - Handles HTTP requests
   - Manages authentication and authorization
   - Coordinates document processing
   - Streams responses for long-running operations

2. **PostgreSQL + PGVector**
   - Stores document metadata and content
   - Manages vector embeddings for semantic search
   - Handles webhook registrations
   - Provides ACID compliance for critical operations

3. **Document Storage**
   - Local filesystem storage for PDFs
   - Organized by UUID to prevent collisions
   - Supports future migration to object storage

4. **LLM Service Integration**
   - Uses OpenAI's GPT-4 for text analysis
   - Handles field extraction and QA
   - Performs risk analysis
   - Manages token usage and rate limits

## Data Model

### Documents
```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY,
    filename TEXT NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);
```

### Webhooks
```sql
CREATE TABLE webhooks (
    id UUID PRIMARY KEY,
    url TEXT NOT NULL,
    events TEXT[] NOT NULL,
    secret TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Vector Store
- Uses pgvector extension
- Stores document chunk embeddings
- Enables semantic search for RAG

## Text Processing Pipeline

1. **PDF Ingestion**
   - Extract text using PyPDF2
   - Fallback to OCR if needed
   - Clean and normalize text
   - Store in database

2. **Text Chunking**
   - Chunk size: 1000 chars
   - Overlap: 200 chars
   - Preserve paragraph boundaries
   - Maintain document structure

3. **Field Extraction**
   - Use structured prompts
   - Extract key contract fields
   - Validate field formats
   - Store normalized data

4. **Vector Search**
   - Generate embeddings
   - Store in PGVector
   - Use approximate nearest neighbors
   - Filter by document ID

## Security Considerations

1. **Authentication & Authorization**
   - JWT-based auth
   - Role-based access control
   - Rate limiting per client
   - API key management

2. **Data Protection**
   - TLS for all connections
   - Encrypted storage
   - Secure webhook signatures
   - Sanitized user input

3. **PDF Security**
   - Virus scanning
   - Size limits
   - Format validation
   - Content type checks

## Fallback Behavior

1. **Text Extraction**
   - PyPDF2 -> OCR cascade
   - Multiple OCR attempts
   - Manual review flag

2. **Field Extraction**
   - Multiple prompt attempts
   - Confidence scoring
   - Human review queue

3. **Question Answering**
   - Multiple retrieval attempts
   - Citation verification
   - Graceful degradation

## Performance Optimization

1. **Caching**
   - Redis for hot paths
   - Embedding cache
   - Response cache
   - Rate limit cache

2. **Async Processing**
   - Background tasks
   - Webhook retries
   - Batch processing
   - Connection pooling

3. **Resource Management**
   - Connection pooling
   - Token budgeting
   - Rate limit buffers
   - Memory management

## Monitoring & Metrics

1. **System Health**
   - CPU/Memory usage
   - Response times
   - Error rates
   - Queue lengths

2. **Business Metrics**
   - Documents processed
   - Fields extracted
   - Questions answered
   - Risk findings

3. **Cost Tracking**
   - Token usage
   - Storage usage
   - API calls
   - Processing time

## Future Improvements

1. **Features**
   - Multi-language support
   - Template matching
   - Custom risk rules
   - Batch processing

2. **Infrastructure**
   - Cloud storage
   - Load balancing
   - Geographic distribution
   - Auto-scaling

3. **Intelligence**
   - Custom models
   - Active learning
   - Confidence scoring
   - Automated QA