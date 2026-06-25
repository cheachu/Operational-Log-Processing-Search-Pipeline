# Operational Log Processing & Search Pipeline

A production-ready system for processing, storing, and searching 100,000+ operational logs using a hybrid approach: **keyword search** (Elasticsearch) for exact phrase matching and **semantic search** (FAISS) for finding similar issues regardless of exact wording.

**Use Case:** You have tons of server logs. This system lets you find bugs faster—either by searching for specific error messages or by describing what went wrong in plain English.

---

## How It Works (High-Level)

```
1. Generate fake logs (100k records) with realistic scenarios
   ↓
2. Clean and prepare the data (extract, transform)
   ↓
3. Send data to two parallel search engines:
   - Elasticsearch: Fast keyword search ("NullReferenceException")
   - FAISS: Semantic search ("database completely broken")
   ↓
4. Query via FastAPI web interface
```

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                   Data Generation Layer                         │
│                                                                 │
│  generate_logs.py → Creates 100k synthetic logs                 │
│  (timestamps, services, error messages, response times)         │
└─────────────┬───────────────────────────────────────────────────┘
              │
              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    ETL Processing Layer                         │
│                  (src/pipeline/)                                │
│                                                                 │
│  extractor.py   → Reads JSON logs into memory                   │
│  transform.py   → Cleans data, fixes types, combines fields     │
│  loader.py      → Sends data to search engines                  │
└─────────────┬───────────────────────────────────────────────────┘
              │
              ├─────────────────────────┬────────────────────────┐
              ↓                         ↓                        ↓
   ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
   │  Elasticsearch   │    │     FAISS        │    │   embedder.py    │
   │ (Keyword Search) │    │ (Semantic Search)│    │ (Text→Vectors)   │
   │                  │    │                  │    │                  │
   │ Fast phrase      │    │ Converts text to │    │ Uses all-MiniLM  │
   │ matching via     │    │ 384D vectors for │    │ model to convert │
   │ BM25 algorithm   │    │ similarity calc  │    │ logs to vectors  │
   └────────┬─────────┘    └────────┬─────────┘    └──────────────────┘
            │                       │
            └───────────┬───────────┘
                        ↓
          ┌─────────────────────────────┐
          │    FastAPI Server           │
          │  (src/api/)                 │
          │                             │
          │  /search/keyword            │
          │  /search/semantic           │
          │  /docs (Swagger UI)         │
          └─────────────────────────────┘
                        ↑
                    Users query via:
                http://localhost:8000/docs
```

**Key Components:**

- **Elasticsearch:** Handles traditional keyword search using BM25 relevance scoring
- **FAISS:** Facebook's vector search library for semantic similarity
- **embedder.py:** Converts text to numerical vectors (384 dimensions) using AI
- **FastAPI:** Web API that bridges both search engines

---

## Tech Stack

| Technology | Purpose | Why? |
|---|---|---|
| **Python 3.10+** | Core language | Data science friendly, simple syntax |
| **Pandas** | Data cleaning & transformation | Fast data manipulation, handles 100k rows easily |
| **Elasticsearch 8.12+** | Keyword search engine | Production-grade, built for log analysis |
| **FAISS** | Vector search engine | Extremely fast similarity search on 384D vectors |
| **Sentence-Transformers** | AI text embeddings | Converts text to vectors using pre-trained models |
| **FastAPI** | Web API framework | Modern, fast, auto-generates docs |
| **Uvicorn** | ASGI web server | Runs the FastAPI app |
| **Docker** | Container orchestration | Runs Elasticsearch & Kibana isolated |
| **Faker** | Synthetic data | Generates realistic fake log data |

---

## Project Structure Explained

```
Operational Log Processing & Search Pipeline/
│
├── 📄 README.md                    ← You are here
├── 📄 requirements.txt             ← All Python packages to install
├── 📄 docker-compose.yaml          ← Docker config (Elasticsearch + Kibana)
├── 📁 config/
│   └── settings.py                 ← Configuration (paths, API endpoints, model name)
│
├── 📁 data/                        ← Where actual data lives
│   ├── operational_logs.json       ← 100k generated log entries (NDJSON format)
│   ├── operational_logs.csv        ← Same logs in CSV format
│   └── indices/
│       └── logs_vector.index       ← Binary FAISS vector index (pre-computed)
│
├── 📁 scripts/                     ← Standalone scripts to run
│   ├── generate_logs.py            ← Creates 100k fake logs
│   └── pipeline_runner.py          ← Main ETL orchestrator
│
└── 📁 src/                         ← Core application code
    ├── 📁 pipeline/                ← Data cleaning pipeline
    │   ├── __init__.py
    │   ├── extractor.py            ← Reads JSON logs → Pandas DataFrame
    │   ├── transform.py            ← Cleans data, fixes types, combines fields
    │   └── loader.py               ← Sends clean data to Elasticsearch & FAISS
    │
    ├── 📁 search/                  ← Search engine integrations
    │   ├── es_client.py            ← Connects to Elasticsearch, handles keyword search
    │   ├── faiss_client.py         ← Manages FAISS indexes, handles vector search
    │   └── embedder.py             ← Converts text to 384D vectors using AI model
    │
    └── 📁 api/                     ← FastAPI web server
        ├── main.py                 ← Creates FastAPI app, starts server
        ├── 📁 routes/
        │   └── search.py           ← Defines /search/keyword and /search/semantic endpoints
        └── 📁 schemas/
            └── search_schema.py    ← Defines request/response data models
```

### Detailed Component Breakdown

#### **config/settings.py** - Your configuration hub
```python
RAW_DATA_PATH = "data/operational_logs.json"     # Where logs are stored
ES_HOST = "http://localhost:9200"                # Elasticsearch server
ES_INDEX_NAME = "operational-logs"               # Index name in ES
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"        # AI model for vectors
FAISS_INDEX_PATH = "data/indices/logs_vector.index"  # Where vectors are saved
```

#### **src/pipeline/** - ETL (Extract-Transform-Load)
- **extractor.py**: Reads the JSON log file into a Pandas DataFrame
- **transform.py**: Cleans the data
  - Fixes datetime formats
  - Fills missing values
  - Converts categories (service, level) for efficiency
  - Creates `text_for_embedding` field: combines service + level + message
- **loader.py**: Sends data to both search engines

#### **src/search/** - Search engines
- **es_client.py**: Elasticsearch connection
  - Creates index schema (defines which fields are text, which are numbers)
  - Handles BM25 keyword search
  
- **faiss_client.py**: FAISS vector index manager
  - Loads/saves vector indexes to disk
  - Performs similarity search on vectors
  
- **embedder.py**: AI text-to-vector converter
  - Uses `all-MiniLM-L6-v2` model
  - Converts any text string → 384-dimensional vector
  - Used to embed log messages and user queries

#### **src/api/** - Web API
- **main.py**: FastAPI app initialization
  - Starts Uvicorn server on port 8000
  - Registers routes
  
- **routes/search.py**: API endpoints
  - `POST /search/keyword`: Search for exact phrases
  - `POST /search/semantic`: Search by meaning
  
- **schemas/search_schema.py**: Data validation
  - Ensures requests have required fields (query, top_k)

## Installation & Setup

### Prerequisites
- Python 3.10+
- Docker Desktop (for Elasticsearch & Kibana)
- pip (Python package manager)

### Step 1: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- pandas, numpy (data manipulation)
- elasticsearch (keyword search)
- faiss-cpu (vector search)
- sentence-transformers (text→vector conversion)
- fastapi, uvicorn (web API)
- faker (synthetic data)

### Step 3: Start Elasticsearch & Kibana with Docker

```bash
docker compose up -d
```

This starts two containers:
- **Elasticsearch** (port 9200) - stores and searches logs
- **Kibana** (port 5601) - visualization dashboard

Verify they're running:
```bash
# Check Elasticsearch
curl http://localhost:9200

# Visit Kibana dashboard
open http://localhost:5601  # or http://localhost:5601 in browser
```

---

## Execution Workflow

### 1️⃣ Generate Synthetic Logs

Creates 100,000 fake operational logs with realistic scenarios:

```bash
python scripts/generate_logs.py
```

**What it does:**
- Generates logs for 5 services: auth-service, payment-api, inventory-db, frontend-gateway, analytics-worker
- Creates 4 log levels: INFO, WARN, ERROR, CRITICAL
- Produces realistic messages: "User authentication successful", "Database pool reaching max capacity", etc.
- Saves to `data/operational_logs.json` (NDJSON format: one JSON object per line)

**Expected output:**
```
Generated 100000 logs ✓
Saved to data/operational_logs.json
```

### 2️⃣ Run ETL Pipeline

Cleans, processes, and indexes all logs:

```bash
python scripts/pipeline_runner.py
```

**What it does:**

1. **Extract**: Reads 100k logs from JSON into Pandas DataFrame
2. **Transform**: 
   - Fixes timestamp formats
   - Fills missing values
   - Combines fields into `text_for_embedding` (used by AI model)
3. **Load**:
   - Sends structured data to Elasticsearch (for keyword search)
   - Converts text to 384D vectors using AI model
   - Saves vectors to FAISS index (for semantic search)

**Expected output:**
```
=== STARTING OPERATIONAL LOG PIPELINE ===
Extracting 100000 logs...
Transforming unstructured log fields via Pandas...
Initializing embedding model: all-MiniLM-L6-v2...
Generating embeddings... [████████████████████] 100%
Loading to Elasticsearch...
Loading to FAISS...
=== PIPELINE RUN EXECUTED SUCCESSFULLY ===
```

### 3️⃣ Start the FastAPI Server

Launches the web API for querying:

```bash
uvicorn src.api.main:app --reload
```

**What you see:**
```
Uvicorn running on http://127.0.0.1:8000
```

**Visit the interactive docs:**
- Open browser → `http://localhost:8000/docs`
- You'll see Swagger UI with all available endpoints
- Click "Try it out" to test searches

---

## API Usage Examples

### Example 1: Keyword Search

Find logs containing exact error messages.

**Request:**
```bash
curl -X POST "http://localhost:8000/search/keyword" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Database cluster unavailable",
    "top_k": 5
  }'
```

**What it does:**
- Searches Elasticsearch using BM25 algorithm
- Returns top 5 most relevant logs matching the phrase

**Response (example):**
```json
{
  "query": "Database cluster unavailable",
  "search_type": "keyword",
  "count": 5,
  "results": [
    {
      "id": "4102",
      "score": 12.456,
      "data": {
        "timestamp": "2026-06-09T14:22:01Z",
        "service": "inventory-db",
        "level": "CRITICAL",
        "status_code": 503,
        "response_time_ms": 7892,
        "message": "Database cluster unavailable."
      }
    },
    ...more results...
  ]
}
```

### Example 2: Semantic Search

Find logs by *meaning*, not exact wording.

**Request:**
```bash
curl -X POST "http://localhost:8000/search/semantic" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "the database is completely broken",
    "top_k": 3
  }'
```

**What it does:**
1. Converts your query to a 384D vector using AI model
2. Finds logs with vectors closest to your query in vector space
3. Returns most similar logs

**Response (example):**
```json
{
  "query": "the database is completely broken",
  "search_type": "semantic",
  "count": 3,
  "results": [
    {
      "id": "4102",
      "score": 0.8234,
      "data": {
        "timestamp": "2026-06-09T14:22:01Z",
        "service": "inventory-db",
        "level": "CRITICAL",
        "message": "Database cluster unavailable."
      }
    }
  ]
}
```

**Why semantic search is useful:**
- Query: "database down" → Matches: "Database cluster unavailable" ✓
- Query: "server crashed" → Matches: "Critical system failure" ✓
- Query: "payment system broken" → Matches: "Payment API unresponsive" ✓

**The difference:**

| Keyword Search | Semantic Search |
|---|---|
| Looks for exact words | Understands meaning |
| Fast, deterministic | Finds related concepts |
| Good for known error messages | Good for vague descriptions |

---

## Monitoring with Kibana

Kibana visualizes logs stored in Elasticsearch.

### Setup Data View

1. Go to `http://localhost:5601` (Kibana)
2. Click **"Stack Management"** → **"Data Views"**
3. Click **"Create data view"**
4. Name: `operational-logs`
5. Index pattern: `operational-logs`
6. Timestamp field: `timestamp`
7. Click **Create**

### Create Dashboards

Once data view is set up, create visualizations:

**Example 1: Error count by service**
- Visualization type: Pie chart
- Index: operational-logs
- Split slices by: `service.keyword`
- Filter: `level: ERROR`

**Example 2: Response time trend**
- Visualization type: Line chart
- Index: operational-logs
- X-axis: `timestamp`
- Y-axis: Average of `response_time_ms`

**Example 3: Log levels distribution**
- Visualization type: Bar chart
- Index: operational-logs
- X-axis: `level.keyword`
- Y-axis: Count of documents

---

## Troubleshooting

### Problem: Port 9200 or 5601 already in use
```bash
# Kill existing containers
docker compose down

# Remove all containers
docker system prune
```

### Problem: "FileNotFoundError: Log file not found"
Make sure you ran `generate_logs.py` first:
```bash
python scripts/generate_logs.py
```

### Problem: "Connection refused" when accessing API
1. Check if server is running: `http://localhost:8000/`
2. Make sure Docker containers are running: `docker ps`
3. Restart everything:
```bash
docker compose down
docker compose up -d
uvicorn src.api.main:app --reload
```

### Problem: FAISS or embeddings model not downloaded
The first run downloads the `all-MiniLM-L6-v2` model (~22 MB). This may take a minute.

---

## Quick Reference

| Command | Purpose |
|---------|---------|
| `python scripts/generate_logs.py` | Create 100k fake logs |
| `python scripts/pipeline_runner.py` | Run ETL pipeline (extract → transform → load) |
| `docker compose up -d` | Start Elasticsearch + Kibana |
| `docker compose down` | Stop and remove containers |
| `uvicorn src.api.main:app --reload` | Start FastAPI server |
| `curl http://localhost:9200` | Check Elasticsearch status |
| `http://localhost:5601` | Open Kibana dashboard |
| `http://localhost:8000/docs` | Open FastAPI Swagger UI |

---

## Project Flow Summary

```
┌─────────────────────────────────────┐
│  1. Generate Logs                   │
│  $ python scripts/generate_logs.py  │
│  Output: data/operational_logs.json │
└──────────────┬──────────────────────┘
               │
               ↓
┌──────────────────────────────────────────────┐
│  2. Run ETL Pipeline                         │
│  $ python scripts/pipeline_runner.py         │
│                                              │
│  - Extract: Read JSON                        │
│  - Transform: Clean & prepare data           │
│  - Load: Send to ES & FAISS                  │
└──────────────┬───────────────────────────────┘
               │
               ├─────────────────────────────┐
               ↓                             ↓
      ┌─────────────────┐           ┌──────────────┐
      │ Elasticsearch   │           │ FAISS Index  │
      │ (Text search)   │           │ (Vector DB)  │
      └────────┬────────┘           └──────┬───────┘
               │                          │
               └──────────┬───────────────┘
                          ↓
┌─────────────────────────────────────────────┐
│  3. Start API Server                        │
│  $ uvicorn src.api.main:app --reload       │
│  Open: http://localhost:8000/docs          │
└──────────────┬────────────────────────────┘
               │
               ↓
┌─────────────────────────────────────┐
│  4. Search!                         │
│  POST /search/keyword               │
│  POST /search/semantic              │
│  View logs in Kibana                │
└─────────────────────────────────────┘
```

---

## Key Concepts for Beginners

**What are embeddings?**
- Text converted to numbers (vectors)
- Similar text → similar vectors
- Allows machine to understand meaning, not just keywords
- Example: "database down" and "database unavailable" have similar vectors

**Elasticsearch vs FAISS?**
- **Elasticsearch**: Traditional search engine, finds exact words
- **FAISS**: Similarity search, finds related content by meaning

**Why 384 dimensions?**
- The AI model outputs 384 numbers per text
- These 384 numbers represent meaning in high-dimensional space
- More dimensions = more nuanced meaning capture

**What's NDJSON?**
- Newline-Delimited JSON
- One JSON object per line (not one giant array)
- Better for streaming large datasets

---

## Next Steps

1. **Experiment with searches** - Try different queries in the Swagger UI
2. **Create custom Kibana dashboards** - Visualize log patterns
3. **Modify log generation** - Edit `scripts/generate_logs.py` to create different scenarios
4. **Tune API parameters** - Adjust `top_k` to get more/fewer results
5. **Add more services** - Expand the `SERVICES` list in `generate_logs.py`

---

## File Sizes & Performance

- **100k logs**: ~30-50 MB JSON file
- **FAISS index**: ~15-20 MB (384D vectors for 100k logs)
- **Elasticsearch index**: ~50-80 MB (stored documents + inverted index)
- **Total disk**: ~150 MB
- **Search latency**: <100ms typical

---

Happy searching! 🚀