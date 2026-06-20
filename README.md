# CloudSync Pro — Intelligent Customer Support Agent

## Project Overview

This project is an AI-powered customer support agent for **CloudSync Pro**, a fictional SaaS cloud storage platform. The agent automatically detects the customer's persona from their message, retrieves relevant answers from a knowledge base using Retrieval-Augmented Generation (RAG), and generates responses adapted to the detected tone and style.

When the agent cannot resolve an issue confidently, it escalates the conversation to a human support representative and produces a structured handoff summary containing persona, issue context, conversation history, documents consulted, and recommended next steps.

The system runs end-to-end through an interactive command-line interface (`cli.py`).

---

## Tech Stack

| Category | Tool / Library | Version |
|----------|----------------|---------|
| Language | Python | 3.13.5 |
| Agent Framework | LangChain | 1.3.10 |
| LangChain Community | langchain-community | 0.4.2 |
| LangChain OpenAI | langchain-openai | 1.3.2 |
| Text Splitting | langchain-text-splitters | 1.1.2 |
| LLM (optional) | OpenAI GPT-4o-mini | via openai 2.43.0 |
| Embeddings | Sentence Transformers | 5.6.0 |
| Embedding Model | all-MiniLM-L6-v2 | (HuggingFace) |
| Vector Database | ChromaDB | 1.5.9 |
| PDF Loading | pypdf | 6.13.3 |
| PDF Generation | fpdf2 | 2.8.7 |
| Configuration | PyYAML | 6.0.3 |
| Environment | python-dotenv | 1.2.1 |
| CLI UI | Rich | 15.0.0 |
| ML Backend | PyTorch | 2.12.1 |

---

## Architecture Diagram

```mermaid
flowchart TD
    A[User Query] --> B[Persona Detection]
    B --> C[Knowledge Base Retrieval]
    C --> D{Escalation Check}
    D -->|No escalation| E[Adaptive Response Generation]
    D -->|Escalate| F[Human Handoff Summary]
    E --> G[Display Response to User]
    F --> G
    G --> H{User Satisfied?}
    H -->|feedback no| I[Increment Unsatisfied Counter]
    I --> A
    H -->|feedback yes / new query| A

    subgraph Persona Detection
        B1[Regex Pattern Matching]
        B2[Signal Scoring]
        B3[Persona Classification]
        B1 --> B2 --> B3
    end

    subgraph RAG Pipeline
        C1[ChromaDB Vector Search]
        C2[Top-K Chunk Retrieval]
        C3[Relevance Scoring]
        C1 --> C2 --> C3
    end

    subgraph Response Generation
        E1[Persona-Specific Prompt]
        E2[Retrieved Context Injection]
        E3[OpenAI LLM / Template Fallback]
        E1 --> E2 --> E3
    end

    subgraph Escalation Triggers
        D1[No Results]
        D2[Low Confidence]
        D3[Sensitive Topics]
        D4[Repeated Dissatisfaction]
        D5[Explicit Human Request]
    end
```

**Pipeline flow:**

```
User Query
  → Persona Detection (regex-based classifier)
  → Retrieval (ChromaDB + Sentence Transformers)
  → Escalation Check (configurable rules)
  → Response Generation (persona-adaptive, grounded)
  → Human Handoff (if escalated)
```

---

## Persona Detection Strategy

### Classification Method

Persona detection uses a **rule-based regex pattern matcher** implemented in `src/persona_detector.py`. Each incoming message (plus the last 3 user messages for context) is scored against three pattern sets:

| Persona | Score Basis |
|---------|-------------|
| **Technical Expert** | Technical vocabulary (API, OAuth, logs, error codes, HTTP status, etc.) |
| **Frustrated User** | Emotional language, urgency, repeated complaints, exclamation marks |
| **Business Executive** | Business impact, timelines, SLA, concise/summary requests |

The persona with the highest score wins. Confidence is calculated as the winner's share of total matched signals. If no patterns match, the system defaults to **Frustrated User** (conservative empathy-first approach).

### Prompt Design

Once a persona is detected, response generation uses **persona-specific system prompts** defined in `src/response_generator.py`:

- **Technical Expert** — detailed, root-cause oriented, step-by-step troubleshooting
- **Frustrated User** — empathetic, simple language, reassuring, action-oriented
- **Business Executive** — concise, impact-focused, minimal jargon, resolution timelines

All prompts include **grounding rules** that instruct the LLM to answer only from retrieved knowledge base content and to recommend escalation when context is insufficient.

### Rules Used

Example detection rules (regex patterns):

| Persona | Example Rules |
|---------|---------------|
| Technical Expert | `\bapi\b`, `\berror\s*code\b`, `\boauth\b`, `\broot\s*cause\b` |
| Frustrated User | `!{2,}`, `\bnothing\s+works\b`, `\btried\s+everything\b`, `\burgent\b` |
| Business Executive | `\bbusiness\s+impact\b`, `\bwhen\s+will\b`, `\bsla\b`, `\bconcise\b` |

---

## RAG Pipeline Design

### Chunking Strategy

Documents are split using LangChain's `RecursiveCharacterTextSplitter` with:

| Parameter | Value |
|-----------|-------|
| Chunk size | 500 characters |
| Chunk overlap | 50 characters |
| Separators | `\n## `, `\n### `, `\n\n`, `\n`, ` ` (heading-aware) |

Each chunk stores metadata:
- `source` — filename (e.g., `api_authentication.md`)
- `section` — section name or page reference
- `page` — page number (for PDFs)
- `chunk_index` — position within the source document

### Embedding Model

**`all-MiniLM-L6-v2`** via Sentence Transformers (HuggingFace). This model runs locally with no API key required, produces 384-dimensional embeddings, and balances speed with retrieval quality.

### Vector Database Choice

**ChromaDB** was chosen because it:
- Runs locally with zero external infrastructure
- Persists indexes to disk (`./chroma_db`)
- Integrates natively with LangChain
- Supports metadata filtering on retrieved chunks

### Retrieval Strategy

1. User query is embedded with the same model used at index time
2. ChromaDB performs similarity search (L2 distance)
3. Top **k = 4** chunks are returned
4. Distance is converted to a relevance score: `score = 1 / (1 + distance)`
5. Retrieved chunks, sources, and scores are displayed in the CLI

Supported document formats: `.md`, `.txt`, `.pdf`, `.docx`

---

## Escalation Logic

All escalation criteria are **configurable** in `config.yaml`.

### Escalation Triggers

| Trigger | Description | Config Key |
|---------|-------------|------------|
| No results | Knowledge base returns zero chunks | `escalate_on_no_results` |
| Low confidence | Max retrieval score below threshold | `escalate_on_low_confidence` |
| Sensitive topics | Billing, legal, fraud, account closure keywords | `escalate_on_sensitive_topics` |
| Repeated dissatisfaction | User submits `feedback no` N times | `max_unsatisfied_turns` |
| Explicit request | User asks to speak to a human | (hardcoded phrases) |

### Confidence Thresholds

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `min_retrieval_score` | `0.15` | Minimum relevance score (0–1) to avoid low-confidence escalation |
| `max_unsatisfied_turns` | `2` | Unsatisfied feedback count before auto-escalation |

### Human Handoff Summary

When escalation occurs, a structured JSON summary is generated:

```json
{
  "persona": "Frustrated User",
  "issue": "Unable to reset password",
  "conversation_history": [...],
  "documents_used": ["password_reset_guide.pdf"],
  "attempted_steps": ["Provided guidance from: password_reset_guide.pdf"],
  "recommendation": "Investigate account lock status"
}
```

---

## Setup Instructions

### Prerequisites

- Python 3.11 or later
- pip package manager
- ~2 GB disk space (for embedding model and PyTorch)

### Step 1 — Clone and enter the project

```bash
cd New_project
```

### Step 2 — Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure environment variables (optional)

```bash
copy .env.example .env    # Windows
# cp .env.example .env    # macOS / Linux
```

Edit `.env` and set your OpenAI API key (see below). The agent works without it using template-based fallback responses.

### Step 5 — Build the knowledge base index

```bash
python scripts/build_kb.py
```

This generates the PDF knowledge base document, loads all 15 support articles from `docs/`, chunks them, embeds them, and stores the index in `./chroma_db`.

### Step 6 — Run the chatbot

```bash
python cli.py
```

### Step 7 — Run automated tests (optional)

```bash
python scripts/test_agent.py
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Optional | OpenAI API key for GPT-4o-mini response generation. Without it, the agent uses grounded template responses from retrieved content. |

Example `.env` file:

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

No other API keys are required. Embeddings run locally via Sentence Transformers.

---

## Example Queries

| # | Query | Expected Persona | Expected Behavior |
|---|-------|------------------|-------------------|
| 1 | *"Can you explain the API authentication failure and provide error details for AUTH-401?"* | Technical Expert | Detailed technical response from `api_authentication.md` |
| 2 | *"I've tried everything and nothing works! I can't reset my password!!"* | Frustrated User | Empathetic response with steps from `password_reset_guide.pdf` |
| 3 | *"How does this sync outage impact operations and when will it be resolved?"* | Business Executive | Concise impact summary from `sla_policy.md` and `incident_response.md` |
| 4 | *"I need a refund for my last invoice, this charge is unacceptable"* | Frustrated User | Escalation — sensitive billing topic detected |
| 5 | *"How do I configure SAML SSO with Azure AD?"* | Technical Expert | Step-by-step guide from `sso_configuration.md` |
| 6 | *"What are the webhook retry policies for failed deliveries?"* | Technical Expert | Technical answer from `integration_webhooks.md` |
| 7 | *"Please connect me to a real person, I've been going in circles"* | (any) | Escalation — explicit human support request |

### CLI Commands

| Command | Action |
|---------|--------|
| `quit` / `exit` | End the session |
| `reset` | Clear conversation history |
| `feedback yes` | Mark last response as satisfactory |
| `feedback no` | Mark as unsatisfactory (counts toward escalation) |
| `handoff` | Display the last escalation handoff summary |

---

## Known Limitations

| Limitation | Description | Future Improvement |
|------------|-------------|-------------------|
| Rule-based persona detection | Uses regex patterns, not an LLM classifier. May misclassify ambiguous messages. | Replace with LLM-based or fine-tuned classification model |
| Local embeddings only | `all-MiniLM-L6-v2` is fast but less accurate than larger models (e.g., `bge-large`). | Support OpenAI or Cohere embeddings for higher retrieval quality |
| No conversation memory beyond session | Conversation history is in-memory only; lost on exit. | Persist sessions to SQLite or Redis |
| Template fallback without OpenAI | Without an API key, responses use simple templates rather than natural language generation. | Add Ollama/local LLM support as an alternative |
| Single-language support | Knowledge base and detection rules are English only. | Add multilingual embedding models and pattern sets |
| No web UI | CLI only (Streamlit/Gradio listed as bonus). | Add a Streamlit chat interface |
| ChromaDB deprecation warnings | LangChain's built-in Chroma wrapper is deprecated. | Migrate to `langchain-chroma` package |
| Sensitive topic false positives | Keywords like "charge" may escalate billing-adjacent queries that could be answered from docs. | Use intent classification instead of keyword matching |

---

## Project Structure

```
New_project/
├── cli.py                      # Interactive CLI chatbot
├── config.yaml                 # Escalation and RAG configuration
├── requirements.txt
├── .env.example
├── docs/                       # 15 knowledge base articles (14 MD/TXT + 1 PDF)
├── src/
│   ├── agent.py                # Main orchestrator
│   ├── persona_detector.py     # Persona classification
│   ├── rag.py                  # RAG pipeline
│   ├── response_generator.py   # Adaptive response generation
│   └── escalation.py           # Escalation logic and handoff
├── scripts/
│   ├── build_kb.py             # Index knowledge base
│   ├── generate_pdf.py         # Generate PDF knowledge base doc
│   └── test_agent.py           # End-to-end test suite
└── chroma_db/                  # Persisted vector index (generated)
```
