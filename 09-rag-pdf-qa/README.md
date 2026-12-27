# 09 · RAG PDF Q&A

Upload a PDF, index it into **Pinecone**, and ask grounded questions answered by **Groq** with inline page citations, isolated namespaces, a similarity score gate, and optional **LangSmith** tracing — wrapped in a **Streamlit** web UI.

> **Live Demo:** [rag-pdf-aa.streamlit.app](https://rag-pdf-aa.streamlit.app/)

---

## ✨ Features

- **PDF Ingestion (`ingest.py`)** — Extracts text page-by-page with `pypdf`, splits into overlapping chunks (`1000` chars / `200` overlap), embeds with Pinecone Inference (`llama-text-embed-v2`, `1024` dim), and upserts into a standard Pinecone serverless vector index.
- **Namespace Isolation & Idempotent Re-indexing** — Each uploaded PDF gets its own Pinecone namespace (slugified filename) and deterministic chunk IDs (`{namespace}-chunk-{i}`), so PDFs never mix and re-uploading overwrites instead of duplicating vectors.
- **Grounded Retrieval & Score Gate (`query.py`)** — Runs cosine similarity search (`similarity_search_with_score`), skips calling the LLM when the top chunk falls below `min_score` (default `0.20`), and prompts Groq to answer **only** from retrieved context with `[Page X]` citations.
- **Interactive Streamlit UI (`app.py`)** —
  - Sidebar PDF uploader & indexer with live status feedback
  - Namespace selector showing chunk counts per document
  - Live `Top-K` and `Min similarity score` sliders
  - Per-namespace chat history with expandable **Sources** (page, file, score, snippet)
  - Modal delete confirmation (`@st.dialog`) with `try / except PineconeException` error handling
- **Optional LangSmith Tracing** — Automatically traces prompts, token counts, latency, and outputs when `LANGSMITH_*` env vars are configured.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Ingest["Ingest Pipeline (ingest.py)"]
        A["PDF Upload"] --> B["pypdf\n(Page Documents)"]
        B --> C["RecursiveCharacterTextSplitter\n(1000 chars / 200 overlap)"]
        C --> D["PineconeEmbeddings\n(llama-text-embed-v2, 1024-dim)"]
        D --> E[("Pinecone Index\n(namespace per PDF)")]
    end

    subgraph Query["Query Pipeline (query.py)"]
        Q["User Question"] --> QE["PineconeEmbeddings\n(same model)"]
        QE --> E
        E -->|"Top-K (doc, score)"| G{"top_score >= min_score?"}
        G -->|"No"| N["Skip LLM:\n'I don't know...'"]
        G -->|"Yes"| P["Grounded Prompt\n(rules + context + question)"]
        P --> L["ChatGroq\n(temperature=0)"]
        L --> R["Answer + Page Citations"]
    end
```

---

## 🛠️ Tech Stack

| Layer         | Technology                                                             |
| :------------ | :--------------------------------------------------------------------- |
| Framework     | LangChain (`langchain`, `langchain-core`, `langchain-text-splitters`)  |
| LLM           | Groq Cloud (`langchain-groq`, e.g. `openai/gpt-oss-120b`)              |
| Embeddings    | Pinecone Inference (`llama-text-embed-v2`, `1024` dim)                 |
| Vector DB     | Pinecone Serverless (`cosine`, AWS `us-east-1`, standard vector index) |
| PDF Parser    | `pypdf` (direct reader into LangChain `Document` objects)              |
| UI            | Streamlit (`@st.dialog`, `@st.cache_resource`, `st.session_state`)     |
| Observability | LangSmith (optional)                                                   |
| Packaging     | `uv` (Python `3.12+`) + exported `requirements.txt` for cloud deploy   |

---

## 📁 Project Structure

```text
09-rag-pdf-qa/
├── data/                 # Drop local test PDFs here (*.pdf gitignored)
├── ingest.py             # Ensure index, load PDF, split, embed, upsert
├── query.py              # Verify index, retrieve, score gate, prompt, Groq CLI
├── app.py                # Streamlit UI reusing ingest.py & query.py
├── .env.example          # Environment variable template
├── .python-version       # Pinned to 3.12 for deployment compatibility
├── pyproject.toml        # uv project dependencies
├── uv.lock               # Locked dependency graph
└── requirements.txt      # Exported non-dev deps for Streamlit Cloud
```

---

## 🔐 Environment Variables

Copy `.env.example` to `.env` and fill in your keys:

| Variable              | Required | Description                                                                                                                           |
| :-------------------- | :------: | :------------------------------------------------------------------------------------------------------------------------------------ |
| `GROQ_API_KEY`        |   Yes    | Groq API key for LLM inference                                                                                                        |
| `GROQ_MODEL`          |   Yes    | Groq model ID (e.g. `openai/gpt-oss-120b`)                                                                                            |
| `PINECONE_API_KEY`    |   Yes    | Pinecone API key                                                                                                                      |
| `PINECONE_INDEX_NAME` |   Yes    | Standard serverless index name (e.g. `rag-pdf-qa`, `1024` dim, `cosine`)                                                              |
| `LANGSMITH_TRACING`   |    No    | Set to `true` to enable tracing                                                                                                       |
| `LANGSMITH_API_KEY`   |    No    | LangSmith API key                                                                                                                     |
| `LANGSMITH_ENDPOINT`  |    No    | Required for non-default regions (e.g. `https://aws.api.smith.langchain.com` for AWS US, `https://eu.api.smith.langchain.com` for EU) |

> **Important:** Create a **standard vector index** (via `pc.create_index(...)` in `ingest.py`), not Pinecone's UI "Document Schema" / integrated-inference wizard, which rejects `PineconeVectorStore` writes.

---

## 🏃 Run Locally

```bash
cd 09-rag-pdf-qa
cp .env.example .env   # Fill in GROQ_* and PINECONE_* keys
uv sync
```

### 1. Run the Streamlit Web App (recommended)

```bash
uv run streamlit run app.py
```

Upload any PDF in the sidebar, click **Index PDF**, and start asking questions.

### 2. Optional: CLI Ingest & Query

Put a sample PDF at `data/eBook-How-to-Build-a-Career-in-AI.pdf` (or update `FILE_PATH` in `ingest.py`), then:

```bash
uv run ingest.py   # Creates/checks index, chunks, embeds & upserts
uv run query.py    # Interactive terminal Q&A with namespace picker
```

---

## ☁️ Deploy to Streamlit Community Cloud

1. Push `09-rag-pdf-qa/` to GitHub (confirm `.env` and `data/*.pdf` are **not** committed).
2. Go to [share.streamlit.io](https://share.streamlit.io/) → **Create app**.
3. Configure:
   - **Repository:** `TheUzair/AI-Learning-Lab`
   - **Branch:** `main`
   - **Main file path:** `09-rag-pdf-qa/app.py`
   - **Advanced settings → Python version:** `3.12`
4. Open **Settings → Secrets** and add (TOML format):
   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   GROQ_MODEL = "openai/gpt-oss-120b"
   PINECONE_API_KEY = "your_pinecone_api_key"
   PINECONE_INDEX_NAME = "rag-pdf-qa"
   ```
5. Deploy! Streamlit Cloud automatically installs `09-rag-pdf-qa/requirements.txt`.

> Note: Since the app uses a shared Pinecone index, anyone with the live URL can upload or delete PDFs inside it. For multi-tenant production auth, see Project 09+ Capstone (`pgvector` / Supabase).

---

## 💡 Key Learnings

1. **Standard vs. Schema Index in Pinecone** — Pinecone's console wizard defaults to a Document Schema index (server-side integrated embeddings) that rejects `PineconeVectorStore` writes; creating the index with `pc.create_index(dimension=1024, metric="cosine")` guarantees compatibility.
2. **Matching Embedding Dimensions & Models** — Both `ingest.py` and `query.py` must use the exact same embedding model (`llama-text-embed-v2`, `1024` dim) so vectors share the same space.
3. **Real Cosine Similarity Gap** — On-topic questions scored **`0.50–0.60`** while out-of-scope questions scored **`~0.06`**, making a `0.20` score gate an effective way to save tokens and stop hallucinations.
4. **Pinecone SDK v8 `__default__` Namespace** — `describe_index_stats().namespaces` reports the default namespace as `'__default__'`, while LangChain expects `""` — handled explicitly via `normalize_namespace()`.
5. **LangSmith AWS Region Endpoint** — Accounts hosted on `aws.smith.langchain.com` return `403 Forbidden` against the default GCP endpoint until `LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com` is set.
6. **Direct `pypdf` vs. `langchain-community`** — Removed `langchain-community` (sunset/unmaintained) in favor of a 10-line `pypdf.PdfReader` wrapper producing `langchain_core.documents.Document` objects.
