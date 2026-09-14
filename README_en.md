English | [中文](./README.md)

# TraceBack — Socratic AI Tutor powered by RAG + LangGraph

> An intelligent mistake-learning system that uses RAG and LangGraph Agents to guide students through Socratic questioning instead of giving direct answers.

TraceBack is an AI agent system designed for learning. Its core idea: **never give the answer directly — use Socratic questioning to guide students to think for themselves**. The system retrieves precise knowledge from a vector knowledge base via RAG (Retrieval-Augmented Generation), then orchestrates multi-turn guided dialogue using a LangGraph StateGraph agent, helping students deeply understand the knowledge behind their mistakes.

---

## Key Features

- **Full RAG Pipeline** — Document upload → intelligent chunking → embedding → Milvus storage → hybrid retrieval → reranking → LLM generation
- **LangGraph Dual-Mode Agent** — Normal Q&A mode and Socratic guided-learning mode, both orchestrated via StateGraph
- **Vector Knowledge Base** — Milvus 1024-dim vectors, 18-field schema, permission isolation (private/public), metadata filtering, knowledge_id management
- **SSE Streaming Output** — Token-level real-time streaming via `astream_events` extracted from inside LangGraph
- **Mistake Book Closed Loop** — Automatically extracts mistake info during conversation; guided mode saves from cache, normal mode writes directly from Python backend; supports review status management

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Vue 3 Frontend (Port 5173)                      │
│          Element Plus · Pinia · Vue Router · SSE Fetch               │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ Vite Proxy
            ┌───────────────┼───────────────┐
            ▼                               ▼
┌─────────────────────┐         ┌─────────────────────────┐
│  Java Backend (8081) │         │  Python Backend (8000)    │
│  Spring Boot 3.2.5   │◄────────│  FastAPI + LangGraph     │
│  · User/Session/Msg  │  HTTP   │  · RAG Retrieval          │
│  · Mistake CRUD      │  Call   │  · Agent Orchestration    │
│  · File Storage      │         │  · LLM Generation (SSE)   │
│  · Statistics        │         │  · Embedding / Rerank     │
└─────────┬───────────┘         └──────────┬──────────────┘
          │                                │
          ▼                                ▼
   ┌────────────┐               ┌─────────────────────┐
   │  MySQL 8.0  │               │  Milvus v2.6 (Vector) │
   │  RDBMS      │               │  + MinIO (Object)     │
   └────────────┘               └─────────────────────┘
```

**Request routing (Vite Proxy):**
- `/api/users`, `/api/sessions`, `/api/messages`, `/api/mistakes`, `/api/files`, `/api/statistics` → Java Backend
- `/api/chat`, `/api/knowledge` → Python Backend

---

## RAG Technology Stack

### Document Parsing

| Format | Parser | Notes |
|--------|--------|-------|
| PDF | PyMuPDFReader | Groups by 10 pages; falls back to PaddleOCR for scanned PDFs |
| DOCX | LlamaIndex DocxReader | Groups by 10 pages |
| TXT/Markdown | Direct read | — |

### Text Chunking

- **Splitter**: LlamaIndex `SentenceSplitter`
- **chunk_size**: 2048 characters
- **chunk_overlap**: 200 characters
- **Paragraph separator**: `\n\n`
- **Metadata extraction**: Auto-extracts `chapter` (H2 headings), `tags` (H3 headings), keyword-based `difficulty` detection

### Embedding & Storage

- **Embedding model**: DashScope `text-embedding-v4`, 1024 dimensions
- **Vector database**: Milvus v2.6.12 Standalone
- **Index**: `IVF_FLAT`, metric `IP` (inner product), `nlist=128`
- **Collection schema**: 18 fields including `vector(1024)`, `text`, `knowledge_id`, `user_id`, `is_private`, `chapter`, `difficulty`, `tags`, etc.
- **Write path**: Native PyMilvus API direct insert for full field mapping control

### Retrieval

1. **Permission filtering**: `(user_id == '{uid}' || is_private == false)` ensures users see only their private + all public knowledge
2. **Vector retrieval**: LlamaIndex Retriever with configurable `similarity_top_k`
3. **Reranking**: DashScope `gte-rerank-v2` for precision reranking
4. **Deduplication**: `SentenceEmbeddingOptimizer` removes redundant passages based on embedding similarity

### Generation

- **LLM**: Tongyi Qianwen `qwen3-max` via `langchain_community.ChatTongyi`
- **temperature**: 0.7 | **max_tokens**: 2048
- **Streaming**: LangGraph `astream_events(version="v1")` extracts `on_chat_model_stream` events, pushes tokens via SSE

---

## LangGraph Agent Workflow

### Normal Mode

```
                  ┌──────────────┐
   User Query ──▶│ normal_answer │──▶ RAG Retrieve ──▶ Build Context ──▶ LLM Generate ──▶ Response
                  └──────────────┘
```

Single-node flow: retrieve knowledge → assemble prompt → generate answer → auto-save mistake.

### Guided Mode — Socratic Questioning

```
                  ┌────────────────┐
   User Query ──▶│  route_by_cache │
                  └───┬────────┬───┘
           First     │        │ Follow-up (cached)
                     ▼        ▼
           ┌─────────────┐ ┌───────────────┐
           │guide_with_rag│ │guide_with_cache│
           │ RAG + Cache   │ │ Use Cache      │
           └──────┬──────┘ └──────┬────────┘
                  ▼               ▼
            Generate           Generate
            Guided Q           Guided Q
            (no answer)       (adaptive)
                               │
                    ┌──────────┴──────────┐
                    ▼                     ▼
              Correct → Dig deeper   Wrong → Gentle guidance
              Incomplete → Prompt    "I don't know" → Give hints
                    │
                    ▼
           [Finish Learning] ──▶ Save to Mistake Book
```

**Design highlight**: The guided mode only executes RAG retrieval once on the first query, caches the knowledge in `Session.cache`, and reuses it for all follow-up turns — eliminating redundant retrieval overhead.

---

## Full Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Vue 3.5 · Vite 8 · Element Plus · Pinia · Vue Router · Axios · ECharts |
| **Java Backend** | Spring Boot 3.2.5 · Spring Security · MyBatis-Plus · Flyway · MySQL Connector |
| **Python Backend** | FastAPI · LangGraph · LangChain · LlamaIndex · DashScope · PyMilvus |
| **Vector Database** | Milvus v2.6.12 Standalone · MinIO · etcd |
| **RDBMS** | MySQL 8.0 |
| **AI Models** | LLM: Tongyi Qianwen qwen3-max · Embedding: text-embedding-v4 (1024d) · Rerank: gte-rerank-v2 |
| **Document Processing** | PyMuPDF · python-docx · PaddleOCR (scanned PDF fallback) |
| **Deployment** | Docker · Docker Compose · Nginx reverse proxy |

---

## Project Structure

```
Trace-Back/
├── frontend/                   # Vue 3 Frontend
│   └── trace-back/
│       └── src/
│           ├── api/            # API wrappers (Java + Python dual instances)
│           ├── views/          # Page components
│           ├── stores/         # Pinia state management
│           ├── components/     # Shared components (Markdown renderer, rich text editor, etc.)
│           └── utils/          # Utilities (request wrapper, formatters)
├── java-backend/               # Spring Boot Backend
│   └── trace-back/src/main/java/com/traceback/
│       ├── controller/         # REST endpoints
│       ├── service/            # Business logic
│       ├── entity/             # Database entities
│       ├── mapper/             # MyBatis-Plus Mappers
│       └── config/             # Security, CORS, Swagger config
├── python-backend/             # FastAPI + RAG Backend
│   └── app/
│       ├── api/                # Routes (chat.py, knowledge.py)
│       ├── services/           # Core services (agent, rag, llm, prompts)
│       ├── utils/              # Vector store, retriever, text processing
│       ├── models/             # Pydantic request/response models
│       └── config/             # Configuration management
├── doc/                        # Project docs (API, database, architecture, requirements)
├── start.bat                   # One-click local startup script
└── deploy.py                   # Remote deployment script (gitignored)
```

---

## Quick Start

### Prerequisites

- Java 17+
- Python 3.9+
- Node.js 18+
- Docker & Docker Compose

### Local Setup

```bash
# 1. Clone
git clone https://github.com/zxh123456-source/Trace-Back.git
cd Trace-Back

# 2. Configure environment variables
# python-backend/.env
DASHSCOPE_API_KEY=your_dashscope_api_key

# 3. One-click start (Windows)
start.bat

# Or start manually:
# MySQL (Docker)
docker run -d --name mysql-db -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=traceback -p 3306:3306 mysql:8.0

# Milvus (Docker Compose)
cd python-backend && docker compose up -d

# Java Backend
cd java-backend/trace-back && ./mvnw spring-boot:run

# Python Backend
cd python-backend && uvicorn app.main:app --host 0.0.0.0 --port 8000

# Frontend
cd frontend/trace-back && npm install && npm run dev
```

### Access

- Frontend: `http://localhost:5173`
- Java Swagger: `http://localhost:8081/swagger-ui.html`
- Milvus Attu: `http://localhost:8001`

---

## Feature Modules

### AI Dialogue

- **Normal Q&A**: RAG-based knowledge retrieval Q&A with automatic mistake saving
- **Guided Learning**: Socratic questioning through multiple rounds, saves mistakes and knowledge summaries
- SSE streaming output, character-by-character display

### Mistake Book

- Auto-save: guided mode extracts from cache, normal mode Python backend writes directly
- Mistake details: question, error context, knowledge summary, source, chapter, difficulty, tags
- Status management: Pending Review / Mastered, with filtering and search

### Personal Knowledge Base

- File upload: PDF / DOCX / TXT / Markdown with metadata annotation (title, chapter, difficulty, tags)
- Vector retrieval: semantic similarity-based knowledge search
- Permission isolation: private knowledge visible only to owner, public knowledge visible to all
- Delete support (cleans up Milvus vectors)

### Admin Dashboard

- Data analysis dashboard (ECharts visualization)
- Knowledge base management
- User growth trends, mistake tag distribution, and other statistics

---

## License

MIT

---

## Author

Zeng Xuhui — Central South University of Forestry and Technology (International), Software Engineering
