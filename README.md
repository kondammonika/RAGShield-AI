# RAGShield AI – Enterprise GenAI Reliability & Quality Engineering Platform

An AI-powered enterprise knowledge assistant and quality engineering platform designed to validate the reliability of Retrieval-Augmented Generation (RAG) applications.

RAGShield AI retrieves information from enterprise policy documents, generates context-grounded answers using a locally hosted Large Language Model (LLM), and provides automated testing for APIs, document processing, policy integrity, retrieval, and AI response workflows.

## Project Overview

Enterprise AI applications can produce inaccurate answers when documents are outdated, retrieval is incorrect, or generated responses are not grounded in source information.

RAGShield AI addresses these challenges through a document-based RAG application and an automated quality engineering framework.

The project uses fictional HR and travel policy documents to demonstrate enterprise knowledge retrieval, policy version management, and AI application testing.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.11 |
| Backend Framework | FastAPI |
| API | REST APIs |
| Test Automation | Pytest |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| LLM | Llama 3.2 3B |
| LLM Runtime | Ollama |
| Embedding Model | all-MiniLM |
| Vector Database | ChromaDB |
| Document Processing | PyMuPDF |
| API Testing | Python Requests, FastAPI TestClient |
| Data Format | JSON |
| Version Control | Git |

## Architecture

```text
                 ENTERPRISE DOCUMENTS
                    PDF / TXT
                       |
                       v
              DOCUMENT INGESTION
                       |
             Text Extraction
                       |
                  Chunking
                       |
             Metadata Validation
                       |
                       v
              EMBEDDING GENERATION
                  all-MiniLM
                       |
                       v
                  CHROMADB
                Vector Storage
                       |
                       v
                USER QUESTION
                       |
                       v
              SEMANTIC RETRIEVAL
                       |
                       v
              RETRIEVED CONTEXT
                       |
                       v
               OLLAMA / LLAMA 3.2
                Answer Generation
                       |
                       v
                GENERATED ANSWER
                       |
                       v
                QUALITY VALIDATION
                PYTEST AUTOMATION
```

## Key Features

### 1. Document Ingestion and Processing
- Supports PDF and TXT document uploads.
- Extracts document content using PyMuPDF and text processing.
- Splits documents into chunks for retrieval.
- Generates embeddings and stores them in ChromaDB.
- Validates file type, size, empty documents, and duplicate uploads.

### 2. Retrieval-Augmented Generation
- Uses semantic search to retrieve relevant document chunks.
- Generates responses using locally hosted Llama 3.2 3B through Ollama.
- Uses retrieved document context to ground generated answers.
- Returns source document information with answers.
- Handles questions when relevant information is unavailable.

### 3. Enterprise Policy Version Management
- Extracts policy identifiers, versions, and statuses.
- Validates policy metadata and version transitions.
- Detects duplicate policy versions.
- Maintains active and superseded policy states.
- Automatically supersedes previous active policy versions.
- Excludes superseded policy documents from retrieval.

### 4. AI Quality Engineering and Test Automation
- Maintains a golden question dataset containing factual, missing-information, conflicting-version, and adversarial scenarios.
- Automates API and document ingestion validation.
- Tests policy integrity and version management.
- Validates embedding and retrieval components.
- Tests LLM integration and RAG workflows.
- Collects generated answers and retrieved text contexts for evaluation.

### 5. Automated Regression Testing
- Uses Pytest for automated test execution.
- Supports fixtures, parametrized tests, and mocked integrations.
- Validates application components through a regression test suite.
- Generates JUnit XML test execution reports.

## Quality Validation Results

| Validation | Result |
|---|---:|
| Automated Pytest test cases | 88 passed |
| Golden dataset scenarios executed | 10 completed |
| Evaluation data collection failures | 0 |
| JUnit XML report | Generated |

*Results reflect the current validated project execution.*

## API Endpoints

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Application health check |
| POST | `/api/v1/documents/ingest` | Upload and process documents |
| GET | `/api/v1/documents` | List ingested documents |
| POST | `/api/v1/chat` | Ask questions using RAG |

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Sample Chat Request

```json
{
    "question": "How many annual leave days do employees receive?",
    "top_k": 3
}
```

## Project Structure

```text
RAGShield-AI/
│
├── app/
│   ├── api/
│   │   ├── chat.py
│   │   └── documents.py
│   │
│   ├── rag/
│   │   ├── document_processor.py
│   │   ├── chunker.py
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   ├── qa.py
│   │   ├── policy_metadata.py
│   │   ├── policy_validator.py
│   │   └── policy_activation.py
│   │
│   └── llm/
│       └── ollama_client.py
│
├── tests/
│   ├── api/
│   ├── rag/
│   ├── llm/
│   ├── security/
│   └── regression/
│
├── evaluation/
│   └── ragas/
│       ├── dataset_loader.py
│       └── run_evaluation.py
│
├── datasets/
│   ├── documents/
│   ├── questions/
│   ├── golden_answers/
│   └── adversarial/
│
├── config/
├── docs/
├── reports/
├── results/
├── scripts/
├── storage/
│
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── requirements-evaluation.txt
└── README.md
```

## Setup and Installation

### Prerequisites
- Python 3.11
- Git
- Ollama
- Llama 3.2 3B model
- all-MiniLM embedding model

### 1. Clone the repository

```bash
git clone <(https://github.com/kondammonika/RAGShield-AI)>


### 2. Create a virtual environment

```bash
python -m venv venv

Activate on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Download the Ollama models

```bash
ollama pull llama3.2:3b
ollama pull all-minilm
```

Ensure Ollama is running locally.

### 5. Start the FastAPI application

```bash
python -m uvicorn app.main:app --reload
```

Open:

`http://127.0.0.1:8000/docs`

## Running Automated Tests

Run the complete test suite:

```bash
python -m pytest -q
```

Generate a JUnit XML report:

```bash
python -m pytest -q --junitxml=reports/test-results.xml
```

On Windows environments where third-party pytest plugin auto-loading is blocked by application security policy, the following workaround was used for the validated test run:

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
python -m pytest -q
```

## Evaluation Dataset

The project includes a golden dataset containing 10 scenarios covering:

- Factual question answering.
- Missing information.
- Ambiguous questions.
- Conflicting policy versions.
- Adversarial input scenarios.

The evaluation data collection workflow executes questions against the RAG application and saves generated answers, retrieved text contexts, and expected answers to:

`results/ragas_evaluation_data.json`

## Design Considerations

- Uses locally hosted LLM inference through Ollama.
- Uses ChromaDB for persistent vector storage.
- Maintains policy version integrity during document updates.
- Treats retrieved document content as untrusted input in the generation prompt.
- Separates application functionality from automated quality validation.

## Future Scope

The current project establishes the RAG application and automated quality testing foundation. Advanced metric-based evaluation, dedicated security testing, and CI/CD integration can be added in subsequent iterations.

## Author

**AI Quality Engineering Portfolio Project**

Built to demonstrate the application of Python automation, API testing, RAG architecture, LLM integration, and GenAI quality engineering principles.
The project executes 10 golden dataset scenarios against the RAG application and collects generated answers, retrieved contexts, and expected answers for evaluation. RAGAS metric-based scoring is not yet implemented.
