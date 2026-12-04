# RAGShield AI - API Contract

Version: 1.0  
Environment: Development

## 1. Health API

**Method:** `GET`  
**Endpoint:** `/health`  
**Expected status:** `200`

**Response:**
- `status`: string
- `application`: string

## 2. Document Ingestion API

**Method:** `POST`  
**Endpoint:** `/api/v1/documents/ingest`  
**Content-Type:** `multipart/form-data`

**Supported formats:** PDF, TXT

**Expected statuses:**
- `201`: Document processed
- `409`: Duplicate document
- `413`: File too large
- `415`: Unsupported file type
- `422`: Invalid or corrupted document

## 3. Document Retrieval API

**Method:** `GET`  
**Endpoint:** `/api/v1/documents`  
**Expected status:** `200`

**Response:**
- `documents`: array
- `total`: integer

## 4. Chat API

**Method:** `POST`  
**Endpoint:** `/api/v1/chat`  
**Content-Type:** `application/json`

**Request:**
- `question`: string (required)
- `top_k`: integer (optional, default `3`)

**Validation:**
- `question` cannot be empty and must be a string.
- `question` must not exceed the configured length.
- `top_k` must be within configured limits.

**Expected statuses:**
- `200`: Successful response
- `422`: Invalid request
- `503`: LLM provider unavailable

**Response:**
- `request_id`: string
- `answer`: string
- `sources`: array
- `model`: object

## 5. Evaluation API

**Method:** `POST`  
**Endpoint:** `/api/v1/evaluation/run`

**Request:**
- `dataset`: string (required)
- `provider`: string (required)
- `evaluation_type`: string (required)

**Supported evaluation types:** `rag`, `llm`, `full`

**Expected statuses:**
- `202`: Evaluation accepted
- `401`: Unauthorized
- `403`: Forbidden
- `422`: Invalid request

**Response:**
- `run_id`: string
- `status`: string
- `dataset`: string

## General API Standards

- All JSON responses must follow defined schemas.
- Error responses must contain meaningful error details.
- Request validation must happen before processing.
- API responses must include appropriate HTTP status codes.
- Sensitive information must never appear in API responses.
- Request IDs must support failure investigation.

## QA Architecture

API functional testing will be performed using Python, `requests` or `httpx`, and `pytest`.

RAG evaluation will use RAGAS. LLM evaluation will use DeepEval.

The testing framework will independently determine whether an AI response meets quality requirements.
