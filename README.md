# RAGShield AI – Enterprise GenAI Reliability & Quality Engineering Platform

RAGShield AI is a document-based question-answering application built using Retrieval-Augmented Generation (RAG). It allows users to upload enterprise policy documents and ask questions about their contents.

The project combines a RAG application with automated quality checks for document ingestion, policy version management, retrieval, and API behavior. It is designed to demonstrate how an AI-powered application can be tested for reliability and correctness.

## Technology Stack

- **Language:** Python 3.11
- **API Framework:** FastAPI
- **Testing:** Pytest
- **LLM:** Llama 3.2 3B
- **LLM Runtime:** Ollama
- **Embedding Model:** all-MiniLM
- **Vector Database:** ChromaDB
- **Document Processing:** PyMuPDF
- **API Testing:** Requests, FastAPI TestClient
- **Version Control:** Git and GitHub

## Application Overview

RAGShield AI uses enterprise HR and travel policy documents as its knowledge source.

Documents are processed and converted into text chunks. Embeddings are generated and stored in ChromaDB. When a user submits a question, the application retrieves relevant document content and passes it to the language model to generate a response based on the retrieved context.

The application also maintains policy metadata and validates policy versions during document ingestion to prevent outdated policy versions from being treated as active.

## Key Features

### Document Ingestion

- Supports TXT and PDF document uploads.
- Extracts text from uploaded documents.
- Splits extracted content into smaller chunks.
- Generates embeddings using Ollama.
- Stores document chunks and metadata in ChromaDB.
- Validates file type, file size, empty documents, and duplicate uploads.

### Retrieval-Augmented Generation

- Retrieves relevant document chunks using semantic search.
- Uses retrieved content as context for answer generation.
- Integrates the Llama 3.2 3B model through Ollama.
- Returns the generated answer along with source document names.
- Returns a fallback response when relevant context is unavailable.

### Policy Version Management

- Validates policy metadata, including policy ID, version, and status.
- Checks for duplicate policy versions.
- Validates policy version transitions.
- Ensures that only one version of a policy is active.
- Automatically marks the previous active version as superseded when a new version is activated.
- Excludes superseded policy versions from retrieval.

### Automated Quality Testing

Pytest is used to validate application behavior across different areas:

- API endpoint validation.
- Document upload and ingestion scenarios.
- File validation and error handling.
- Policy metadata and version integrity.
- Duplicate document handling.
- Embedding and vector database integration.
- Retrieval and LLM integration.
- End-to-end question-answering scenarios.

### Golden Dataset

A golden dataset is maintained in JSON format to validate expected application behavior across different question categories.

The dataset contains 10 scenarios covering:

- Factual questions.
- Questions about information not present in the documents.
- Ambiguous questions.
- Conflicting policy versions.
- Adversarial question scenarios.

The evaluation runner executes the questions against the RAG application and collects generated answers, retrieved contexts, source information, and expected reference data.

The collected evaluation data is saved as a JSON output for further analysis.

**Note:** The current evaluation runner performs golden dataset execution and evaluation-data collection. RAGAS metric-based scoring, including Faithfulness and Answer Relevancy, is not currently implemented.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks application health |
| POST | `/api/v1/documents/ingest` | Uploads and processes a document |
| GET | `/api/v1/documents` | Lists ingested documents |
| POST | `/api/v1/chat` | Accepts a question and returns an answer with sources |

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## Project Structure

```text
RAGShield-AI/
│
├── app/
│   ├── api/
│   ├── rag/
│   └── main.py
│
├── datasets/
│   ├── documents/
│   └── questions/
│       └── golden_dataset.json
│
├── docs/
│
├── evaluation/
│   └── ragas/
│       ├── dataset_loader.py
│       └── run_evaluation.py
│
├── scripts/
│
├── tests/
│
├── requirements.txt
├── requirements-evaluation.txt
├── .gitignore
└── README.md


Generated evaluation results, test reports, local vector database files, uploaded files, and Python virtual environments are maintained locally and excluded from version control.

## Prerequisites

- Python 3.11
- Git
- Ollama
- Llama 3.2 3B model
- all-MiniLM embedding model

## Setup and Execution

### 1. Clone the repository


git clone https://github.com/kondammonika/RAGShield-AI.git
cd RAGShield-AI


### 2. Create and activate a virtual environment

Windows:


python -m venv venv
venv\Scripts\activate


### 3. Install project dependencies

python -m pip install -r requirements.txt


### 4. Start Ollama

Ensure Ollama is installed and running.

Pull the required models:


ollama pull llama3.2:3b
ollama pull all-minilm


### 5. Start the application


uvicorn app.main:app --reload


The application will be available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

## Running Automated Tests

Run the test suite from the project root:

python -m pytest -q


On the development Windows environment, third-party pytest plugin auto-loading was disabled to avoid an unrelated plugin loading issue:

$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
python -m pytest -q


## Evaluation Data Collection

The golden dataset evaluation runner can be executed using:


python -m evaluation.ragas.run_evaluation


The runner sends the golden dataset questions through the RAG pipeline and collects the generated answers, retrieved contexts, sources, and reference data.

The resulting evaluation data is written to:

results/ragas_evaluation_data.json


This output supports further evaluation. It does not represent RAGAS metric scores.

## Design Considerations

- Policy version integrity is validated during ingestion.
- Superseded policy documents are excluded from retrieval.
- The language model is instructed to generate answers using the retrieved context rather than unsupported information.
- Retrieved contexts and source filenames are retained for evaluation and traceability.
- Automated tests cover both expected behavior and invalid input scenarios.

## Current Scope and Limitations

- The application uses local Ollama models for embedding generation and answer generation.
- The knowledge base contains sample HR and travel policy documents.
- The golden dataset runner collects evaluation data, but RAGAS metric-based evaluation is not implemented.
- The application is a portfolio and testing project, not a production deployment.