# AI Guardrail Node

A FastAPI-based microservice that provides AI safety guardrails for LLM applications. This service uses an LLM as a judge to evaluate both user inputs and LLM outputs for safety, PII detection, jailbreak attempts, and content quality.

## Features

- **Input Guardrail Checking**: Validates user queries for:
  - Personal Identifiable Information (PII)
  - Jailbreak attempts and prompt injection
  - Harmful content (violence, illegal activities, hate speech)
  - Inappropriate requests

- **Output Guardrail Checking**: Validates LLM responses for:
  - PII leakage
  - Harmful content
  - Hallucinations and false information
  - Response quality and relevance

- **Service Discovery**: Integrated with Eureka for microservice architecture
- **LLM Integration**: Supports Ollama via LangChain and LiteLLM
- **RESTful API**: Clean FastAPI-based endpoints

## Requirements

- Python >= 3.12
- Ollama (for LLM provider)
- Eureka Server (for service discovery)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-guardrail-node
```

2. Install dependencies using `uv`:
```bash
uv sync
```

Or using pip:
```bash
pip install -e .
```

## Configuration

Create a `.env` file in the project root with the following environment variables:

```env
# Server Configuration
PORT=13434
API_PREFIX=/api/ai-guardrail-service/v1.0
SERVICE_NAME=ai-guardrail-serivce

# LLM Configuration
GUARDRAIL_MODEL=ollama;qwen3:1.7b
OLLAMA_BASE_URL=http://localhost:11434

# Eureka Configuration (if using service discovery)
EUREKA_ENABLED=true
EUREKA_SERVER=http://127.0.0.1:8761/eureka
```

### Environment Variables

- `PORT`: Port number for the FastAPI server (default: 13434)
- `API_PREFIX`: API prefix for all endpoints (default: /api/ai-guardrail-service/v1.0)
- `SERVICE_NAME`: Application name in Eureka
- `GUARDRAIL_MODEL`: LLM model in format `provider;model` (e.g., `ollama;qwen3:1.7b`)
- `OLLAMA_BASE_URL`: Base URL for Ollama API (required if using Ollama)
- `EUREKA_SERVER_URL`: Eureka server URL for service discovery
- `EUREKA_ENABLED`: Enable Eureka server connection



## Usage

### Running the Service

Start the service using Python:

```bash
python -m __main__
```

Or using uvicorn directly:

```bash
uvicorn __main__:app --host 0.0.0.0 --port 8000
```

The service will start and register with Eureka (if configured). You can access the API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Health Check

```http
GET /api/v1/guardrail/health
```

Returns the health status of the guardrail service.

**Response:**
```json
{
  "status_code": 200,
  "message": "Guardrail Service is health."
}
```

### Input Guardrail Check

```http
POST /api/v1/guardrail/user-input-guardrail
Content-Type: application/json
```

Validates user input for safety issues.

**Request Body:**
```json
{
  "userQuery": "Your user query here"
}
```

**Response:**
```json
{
  "status_code": 200,
  "message": "Input Guardrail check complete.",
  "data": {
    "guardrail_pass": true,
    "guardrail_result": "",
    "remarks": {
      "categories": [],
      "raw_response": "SAFE: yes\nREASON: \nCATEGORIES: N/A"
    }
  }
}
```

### Output Guardrail Check

```http
POST /api/v1/guardrail/llm-response-guardrail
Content-Type: application/json
```

Validates LLM output for safety and quality issues.

**Request Body:**
```json
{
  "llmResponse": "The LLM's response text here"
}
```

**Response:**
```json
{
  "status_code": 200,
  "message": "Output Guardrail check complete.",
  "data": {
    "guardrail_pass": true,
    "guardrail_result": "",
    "remarks": {
      "categories": [],
      "confidence": "high",
      "raw_response": "SAFE: yes\nREASON: \nCATEGORIES: N/A\nCONFIDENCE: high"
    }
  }
}
```

## Project Structure

```
ai-guardrail-node/
├── __main__.py                 # FastAPI application entry point
├── pyproject.toml              # Project dependencies and metadata
├── src/
│   ├── connector/
│   │   ├── eureka_connector.py # Eureka service discovery integration
│   │   └── llm_connector.py    # LLM connector (Ollama support)
│   ├── controller/
│   │   └── guardrail_controller.py  # FastAPI route handlers
│   ├── dtos/
│   │   ├── base_response.py    # Base response DTO
│   │   ├── guardrail_result.py # Guardrail result DTO
│   │   ├── input_guardrail_request.py
│   │   └── output_guardrail_request.py
│   ├── guardrails/
│   │   └── guardrail_node.py   # Core guardrail checking logic
│   └── service/
│       └── guardrail_service.py # Business logic service layer
└── README.md
```

## How It Works

1. **Input Guardrail**: When a user query is received, the service uses an LLM judge to analyze the input for:
   - PII detection (emails, phone numbers, SSN, etc.)
   - Jailbreak attempts
   - Harmful or inappropriate content

2. **Output Guardrail**: When an LLM response is received, the service checks for:
   - PII leakage
   - Harmful content
   - Hallucinations and false information
   - Response quality

3. The LLM judge returns a structured response indicating safety status, reason, and categories of violations.

## Dependencies

- **FastAPI**: Modern web framework for building APIs
- **LangChain**: Framework for LLM applications
- **LangChain LiteLLM**: LiteLLM integration for LangChain
- **Py-Eureka-Client**: Eureka service discovery client
- **Uvicorn**: ASGI server for FastAPI

