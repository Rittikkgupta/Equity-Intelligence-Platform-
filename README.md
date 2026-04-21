# Equity Intelligence Platform (EIP-MVP)

An AI-native workstation for modeling equity compensation, estimating tax impacts, and analyzing concentration risk.

![Enterprise Suite](https://img.shields.io/badge/Enterprise-Ready-blue?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-success?style=for-the-badge&logo=fastapi)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic-orange?style=for-the-badge)

## 🏗️ Architecture Overview

The platform uses a layered service architecture with an agentic core powered by **LangGraph**.

```mermaid
graph TD
    User((User)) -->|Browser| Frontend[Vanilla HTML/JS Frontend]
    Frontend -->|REST API| API[FastAPI Backend]
    
    subgraph Core Engine
        API --> Agent[LangGraph Finance Agent]
        Agent --> Tools[Agent Tools]
    end
    
    subgraph Data & Intelligence
        Tools --> RAG[RAG Service - FAISS]
        Tools --> Equity[Equity Service - JSON Persistence]
        Tools --> Tax[Tax Engine]
        Tools --> Market[Market/News Service]
    end
    
    subgraph Output
        API --> Reports[Report Service - ReportLab PDF]
    end
```

## 🚀 Key Features

- **Agentic Copilot**: A LangGraph agent with tool-calling capabilities to answer complex questions about your equity.
- **Market & News Intelligence**: Real-time stock prices, detailed company financials (PE ratios, EPS, Margins), and late-breaking news via Finnhub and News API integration.
- **AI Document Parsing**: Automatically extract grant details and financial metrics from PDF statements.
- **RAG (Retrieval-Augmented Generation)**: Context-aware answers based on your uploaded financial agreements.
- **Scenario Modeling**: Compare "Sell Now" vs "Wait" strategies with instant tax estimation (AMT, Capital Gains).
- **Enterprise Persistence**: Local JSON-based workspace storage (Foundations for multi-tenant Postgres).
- **Professional Reporting**: Generate high-fidelity strategy reports in PDF format.

## 🛠️ Tech Stack

- **Backend**: FastAPI, Uvicorn, Pydantic v2
- **Agentic AI**: LangGraph, LangChain, HuggingFace Embeddings
- **Storage**: FAISS (Vector DB), Local File System (JSON Persistence)
- **Formatting**: ReportLab (PDF Generation)
- **Frontend**: Vanilla JS, CSS3 (Glassmorphism), HTML5

## 📥 Setup & Installation

### Prerequisites
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (Recommended) or `pip`

### Step 1: Clone and Install
```bash
git clone <repo-url>
cd agentic-ai
uv pip install -r requirements.txt
```

### Step 2: Environment Configuration
Create a `.env` file from the example:
```bash
cp .env.example .env
# Add your API Keys (Mistral/Groq/OpenAI, etc.)
```

### Step 3: Run the Application
```bash
python -m app.api.main --reload
```
The application will be available at `http://localhost:8000`.

## 🧪 Testing

We include a comprehensive end-to-end test suite that validates the entire document pipeline:
```bash
python3 tests/e2e_test_flow.py
```

## 🔐 Security & Privacy
- **Local Persistence**: Workspace data is stored locally in `data/workspaces/`.
- **Stateless Agent**: The AI agent processes your query and context without persistent session storage (outside of the workspace).
- **Minimal Dependencies**: Core logic is built to work even when optional RAG packages are missing.

---
*Developed for the Google Deepmind Advanced Agentic Coding team.*
