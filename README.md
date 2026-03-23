# Smart LLM Router: System 1 vs System 2 Query Routing

A hybrid AI routing system that classifies incoming user queries by complexity and sends them to different response paths:

- **System 1** → local low-cost model for simple queries  
- **System 2** → higher-reasoning path for complex queries  

The goal is to balance **cost, latency, and answer quality** instead of sending every request to the same expensive model.

---

## Why this project matters

In real-world AI systems, not every query needs a large reasoning-heavy model.

For example:

- **Simple query**: “What is Docker?”  
- **Complex query**: “Compare RAG and fine-tuning for enterprise search.”

Routing all queries to the same expensive model is wasteful.  
This project demonstrates how to build a more production-aware AI architecture that:

- reduces unnecessary cost
- improves system design realism
- adds observability and evaluation
- exposes routing behavior through a real API

---

## Features

- Embedding-based semantic routing
- Heuristic complexity scoring using keywords and intent signals
- Local lightweight response path using **Ollama**
- FastAPI backend with live `/route` endpoint
- Confidence scoring and fallback behavior
- Estimated cost and latency tracking
- Structured request logging in JSONL format
- Easy and hard benchmark evaluation pipelines

---
```
## High-Level Architecture

User Query
   ↓
Complexity Router
   ├── System 1 (local / cheap path)
   └── System 2 (stronger reasoning path)
   ↓
Response + Metrics + Logs
```

## Routing Logic

The router combines multiple signals:

- **Semantic similarity**

     - Query embeddings are compared against labeled example groups:

        - simple queries

        - complex queries
  
- **Keyword-based complexity cues**

     - Examples:

        - compare

        - design

        - debug

        - root cause

        - tradeoff

- **Intent adjustments**

     - definition-style queries are treated differently from comparison-style queries this helps reduce false positives on queries like

     - “Define debugging.”

     - “What is the root cause?”
  
- **Fallback policy**
  
   - if confidence is very low, the system can escalate to the stronger path

## System Paths

### System 1 — Local Cheap Path

System 1 uses a local Ollama-served model:

- `llama3.2:3b`

This path handles simple queries such as:

- “What is Docker?”
- “What is overfitting?”
- “What is an embedding?”

---

### System 2 — Strong Reasoning Path

System 2 is designed for more complex, reasoning-heavy queries.

Examples:

- “Compare RAG and fine-tuning for enterprise search.”
- “Debug this Python code and explain the root cause.”
- “Design a cost-efficient LLM pipeline.”

Currently, this path is implemented as a reasoning-oriented placeholder, but it can be extended to use a stronger hosted model such as **Anthropic Claude** or another advanced LLM.

---


## API

### Health check

**Endpoint:**
GET /

**Returns:**
{
  "status": "ok",
  "message": "Smart LLM Router API is running"
}

---

### Route a query

**Endpoint:**
POST /route

**Request body:**
{
  "query": "What is Docker?"
}

---

### Example response

{
  "query": "what is docker?",
  "original_route": "system_1",
  "final_route": "system_1",
  "reason": "Simple score (0.159) exceeded complex score (0.056)",
  "confidence": 0.1027,
  "confidence_label": "medium",
  "simple_score": 0.1587,
  "complex_score": 0.0861,
  "keyword_score": 0.0,
  "keyword_hits": [],
  "latency_seconds": 6.8785,
  "estimated_cost_usd": 0.001,
  "response": "Docker is a containerization platform..."
}

---

## Evaluation

The system was evaluated on two benchmarks:

### 1. Easy benchmark

A clean set of clearly simple vs clearly complex queries.

**Results**

- Accuracy: 100%
- Average confidence: 0.1125
- Predicted System 2 rate: 50%

---

### 2. Hard benchmark

A more ambiguous set with:

- keyword traps  
- short-but-complex queries  
- definition-style queries containing complexity terms  

**Results**

- Accuracy: 87.5%
- Average confidence: 0.0661
- Predicted System 2 rate: 62.5%

---

### Hard-set failure analysis

Remaining errors were mostly:

- low-confidence definition-style queries containing terms like:
  - debug
  - root cause

This suggests the router behaves reasonably on ambiguity, but still over-escalates some borderline concept-definition queries.

---

## Logging and Observability

Each request is logged in structured JSONL format with fields such as:

- timestamp  
- query  
- original_route  
- final_route  
- confidence  
- confidence_label  
- latency_seconds  
- estimated_cost_usd  
- model_path  
- response_preview  

This makes it easy to analyze:

- route distribution  
- low-confidence traffic  
- average latency  
- system usage over time  

---

### Example log record

{
  "query": "what is docker?",
  "original_route": "system_1",
  "final_route": "system_1",
  "reason": "Simple score (0.159) exceeded complex score (0.056)",
  "confidence": 0.1027,
  "confidence_label": "medium",
  "latency_seconds": 6.8785,
  "estimated_cost_usd": 0.001,
  "model_path": "system_1_local_llama3.2:3b",
  "response_preview": "Docker is a containerization platform...",
  "timestamp": "2026-03-23T00:58:38.707066"
}

---

## Project Structure
```
smart-llm-router/
├── app/
│   ├── __init__.py
│   ├── router.py
│   ├── systems.py
│   ├── orchestrator.py
│   ├── logger.py
│   ├── evaluate.py
│   └── main.py
├── data/
│   ├── query_examples.py
│   ├── eval_queries.csv
│   ├── eval_queries_hard.csv
│   ├── eval_results.csv
│   └── eval_results_hard.csv
├── logs/
│   └── router_logs.jsonl
├── notebooks/
│   ├── router_01_embeddings.ipynb
│   ├── router_02_basic_router.ipynb
│   ├── router_03_end_to_end.ipynb
│   └── router_04_evaluation.ipynb
├── README.md
└── requirements.txt
```
---

## Tech Stack

- Python  
- FastAPI  
- SentenceTransformers  
- scikit-learn  
- Ollama  
- Llama 3.2 3B  
- Pandas  
- Jupyter Notebook  

---

## How to Run

### 1. Install dependencies

pip install -r requirements.txt

---

### 2. Make sure Ollama is installed

Install Ollama and pull the local model:

ollama pull llama3.2:3b

---

### 3. Start the FastAPI app

python -m uvicorn app.main:app --reload

---

### 4. Open the interactive docs

http://127.0.0.1:8000/docs

---

## Future Improvements

- Connect System 2 to a real hosted reasoning model  
- Add stronger calibration for low-confidence definition-style queries  
- Support 3-way routing:
  - simple  
  - medium  
  - complex  
- Add dashboard visualizations for logs and route analytics  
- Deploy the API publicly  
- Compare local vs hosted System 1 tradeoffs  
- Add request IDs and richer tracing  

---

## Key Takeaways

This project demonstrates that AI systems should be designed as software systems, not just prompt wrappers.

It focuses on:

- routing  
- observability  
- evaluation  
- tradeoffs between cost, latency, and reasoning quality  

Rather than sending every query to the most expensive model, the system attempts to make routing decisions that are more viable in a production environment.
