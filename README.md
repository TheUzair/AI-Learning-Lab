# 🧪 AI Learning Lab

A structured, hands-on journey toward AI Engineering — progressing from core Python fundamentals to full-stack AI applications, neural network architectures, and deep learning models.

---

## 🗺️ Project Roadmap

| #      | Project                                                  | Description                                                                                       | Tech Stack                                                             | Status                                                   |
| :----- | :------------------------------------------------------- | :------------------------------------------------------------------------------------------------ | :--------------------------------------------------------------------- | :------------------------------------------------------- |
| **00** | [**Setup & Python Basics**](00-setup-and-python-basics/) | Tooling setup, modern environment configuration, and Python fundamentals                          | Python, VS Code, Git                                                   | **Complete**                                             |
| **01** | [**CLI Chatbot**](01-cli-chatbot/)                       | Interactive terminal chatbot with conversation memory and LLM integration                         | Python, Groq API, `python-dotenv`                                      | **Complete**                                             |
| **02** | [**Web Chatbot**](02-web-chatbot/)                       | Full-stack conversational AI with dark glassmorphic UI, streaming feedback & rich markdown        | FastAPI, Next.js 16, React 19, Tailwind v4, Groq LPU, UV               | **Complete**                                             |
| **03** | [**Data Explorer**](03-data-explorer/)                   | Exploratory data analysis, visualization, and preprocessing for ML datasets                       | Pandas, NumPy, Matplotlib, Seaborn, Scikit-Learn                       | **Complete**                                             |
| **04** | [**ML API**](04-ml-api/)                                 | Training classical machine learning models and deploying prediction endpoints                     | Scikit-Learn, FastAPI, Docker                                          | **Complete**                                             |
| **05** | [**Micrograd**](05-micrograd/)                           | Building an autograd engine and neural network framework from scratch                             | Pure Python, Math, Backpropagation, PyTorch, Graphviz                  | **Complete**                                             |
| **06** | [**Makemore**](06-makemore/)                             | Character-level bigram language model (count-based & differentiable neural network)               | PyTorch, Neural Networks, Matplotlib, NumPy                            | **Complete**                                             |
| **07** | [**Hugging Face Sentiment**](07-hf-sentiment/)           | Sentiment analyzer with DistilBERT (local PyTorch + Gradio app & live `Transformers.js` HF Space) | Transformers, Gradio, PyTorch, Transformers.js, HF Spaces, UV          | **Complete** ([Live](https://huggingface.co/spaces/TheUzair9/Sentiment-Analyzer)) |
| **08** | [**DevOps Chatbot**](08-devops-chatbot/)                 | Production-shaped Web Chatbot with Docker, Nginx, HTTPS, JSON logging, tests & CI                 | Docker, Compose, Nginx, GitHub Actions, FastAPI, Next.js, Ruff, Pytest | **Complete** ([Live](https://nova-ai-chatbot-delta.vercel.app/)) |
| **09** | [**RAG PDF Q&A**](09-rag-pdf-qa/)                        | Upload PDFs, index into Pinecone namespaces, and ask grounded questions via Groq & Streamlit      | LangChain, Pinecone, Groq, Streamlit, `pypdf`, LangSmith, UV           | **Complete** ([Live](https://rag-pdf-aa.streamlit.app/)) |

---

## 🚀 Completed Milestones

### 00 · Setup & Python Basics

- Configured modern development workflow and virtual environments.
- Practiced core Python constructs, functions, data structures, and script execution.

### 01 · CLI Chatbot

- Built an interactive terminal-based AI assistant powered by the Groq API.
- Implemented environment variable management using `python-dotenv`.
- Designed conversational memory with sliding-window retention to maintain context across turns.
- Handled graceful session exit commands (`exit`, `quit`, `bye`).

### 02 · Modern Web Chatbot (Nova AI)

- **Full-Stack Architecture**: Decoupled high-performance **FastAPI** backend and **Next.js 16 (App Router)** frontend.
- **Groq LPU Acceleration**: Ultra-low latency token generation using `openai/gpt-oss-120b`.
- **Modern Glassmorphic UI**: Translucent dark theme built with React 19 and Tailwind CSS v4, featuring starter prompt cards, real-time generation stopwatch, and pulsing typing animations.
- **Rich Markdown & Code**: Integrated `react-markdown` and `remark-gfm` with language-badged fenced code blocks and single-click copy buttons.
- **Persistent Memory & Sync**: Server-side sliding-window memory saved to JSON, with automatic client history loading and clear chat support.
- **Production-Grade API**: Type-safe Pydantic v2 schemas, W3C-compliant explicit CORS configuration, and interactive OpenAPI documentation at `/docs`.

### 03 · Medical Insurance Data Explorer & ML Baseline

- **Exploratory Data Analysis (EDA)**: Analyzed 1,338 records with demographic and health metrics, isolating smoking status and age as the primary cost drivers.
- **Statistical Visualizations**: Plotted medical charge distribution (histogram/KDE), smoker variance (boxplot), and age vs charges multi-band interaction (scatterplot).
- **Regression Modeling**: Trained a `LinearRegression` model achieving $R^2 = 0.784$ and $MAE = \$4,181.19$.
- **Classification Modeling**: Built a `LogisticRegression` classifier detecting smoker status with $96.6\%$ accuracy, $0.92$ F1-score, and $0.94$ recall.
- **Model Serialization**: Exported trained estimator as `insurance_model.joblib` for deployment in **Project 04 (FastAPI ML Service)**.

### 05 · Micrograd from Scratch (Autograd Engine & Multi-Layer Perceptron)

- **Scalar Autograd Engine (`Value`)**: Built a reverse-mode automatic differentiation engine from first principles. Implemented forward and backward passes for arithmetic operations (`+`, `-`, `*`, `/`, `**`), exponential (`exp`), natural logarithm (`log`), and activation functions ($\tanh$).
- **Dynamic DAG Graph & Topological Sorting**: Implemented recursive graph tracing (`_prev`, `_op`) and topological sorting to traverse nodes in reverse dependency order, automatically propagating gradients via the calculus chain rule.
- **Graphviz Computation Graph Visualization**: Built an interactive visualizer displaying each node's label, forward value (`data`), gradient (`grad`), and generating operation (`_op`).
- **Mathematical Parity with PyTorch**: Benchmarked `micrograd` against `torch.Tensor` using float64 precision (`.double()`), verifying identical forward values ($0.7071$) and analytical gradients across inputs, weights, and biases.
- **Neural Network Architecture from Scratch**: Built modular object-oriented building blocks:
  - `Neuron`: $nin$ random weights, $1$ bias, and $\tanh$ activation ($\text{act} = \tanh(\mathbf{w} \cdot \mathbf{x} + b)$).
  - `Layer`: $nout$ parallel neurons receiving identical input vectors.
  - `MLP`: Multi-layer perceptron chaining layer outputs sequentially ($3 \to 4 \to 4 \to 1$, 41 total parameters).
- **Loss Formulation & 4-Step Training Loop**:
  - Formulated Mean Squared Error (MSE) loss: $\text{Loss} = \sum (y_{\text{out}} - y_{\text{gt}})^2$.
  - Built the end-to-end optimization pipeline: **Forward Pass** $\to$ **Zero Gradients (`p.grad = 0.0`)** $\to$ **Backward Pass (`loss.backward()`)** $\to$ **Parameter Update (`p.data -= lr * p.grad`)**.
  - Trained the network on a binary classification dataset: loss converged from **$3.9625 \to 0.0364$** (99% error reduction) within 20 iterations, driving predictions to match target labels ($[+1, -1, -1, +1]$).
- **Guided Exercises (`micrograd_exercises.ipynb`)**: Verified analytical vs. forward/symmetric finite-difference gradients, extended `Value` with `.log()` for multi-class **Softmax + Negative Log Likelihood (NLL)** loss, and confirmed exact gradient parity against PyTorch (`torch.softmax(..., dim=0)`).
- **Key Engineering & Mathematical Insights**:
  - _Gradient Descent vs. Ascent_: Verified that subtracting the gradient descends downhill toward minimum loss, whereas adding the gradient causes catastrophic loss explosion.
  - _Additive Gradient Accumulation_: Understood why explicit zero-grad is mandatory before every backward pass to prevent gradient accumulation across iterations.
  - _Asymptotic $\tanh$ Behavior_: Recognized that $\tanh$ asymptotically reaches $\pm 1$ only at $\pm \infty$; thus, outputs like $\pm 0.92$ represent optimal convergence.
  - _Reflected Dunder Methods_: Implemented `__radd__` and `__rmul__` so custom scalar objects smoothly interoperate with native Python numerics and built-ins like `sum()`.

### 06 · Makemore (Character-Level Bigram Language Model)

- **Dataset & Vocabulary Pipeline (`names.txt`)**: Processed `32,033` names (`228,146` bigram pairs) using a `27`-token vocabulary (`'.'` boundary token at index `0` and `'a'`–`'z'` at `1`–`26`) with bidirectional `stoi`/`itos` mappings.
- **Statistical Count-Based Bigram Model**: Built a $27 \times 27$ bigram frequency tensor `N`, rendered a full character-pair heatmap with `matplotlib`, applied add-1 smoothing (`N + 1`), and normalized rows into conditional probabilities (`P /= P.sum(1, keepdim=True)`), achieving an average Negative Log Likelihood (NLL) of **`2.4546`**.
- **Differentiable Single-Layer Neural Network**: Implemented the bigram model as a single linear layer (`xenc = F.one_hot(xs, 27).float()`, `logits = xenc @ W` with `W` shaped $27 \times 27$), manual Softmax (`logits.exp()` + row normalization), and vectorized NLL loss with L2 regularization (`0.01 * (W**2).mean()`).
- **Gradient Descent Optimization & Parity**: Trained `W` over 100 steps (`lr=50`) using PyTorch autograd (`W.grad = None`, `loss.backward()`), converging loss from **`3.7686` $\to$ `2.4901`** and matching the statistical count model's probability table.
- **Deterministic Autoregressive Sampling**: Generated new names character-by-character using `torch.Generator().manual_seed(2147483647)` and `torch.multinomial(...)`, producing nearly identical outputs across both models (`cexze.`, `konimittain.`, `llayn.`, `ka.`).
- **Key Engineering & Mathematical Insights**:
  - _One-Hot Matrix Multiplication as Table Lookup_: Verified `(xenc @ W)` selects the row of `W` corresponding to the active character index.
  - _Broadcasting & `keepdim=True`_: Confirmed preserving rank `[27, 1]` during `sum(1, keepdim=True)` is required to normalize rows rather than columns.
  - _Smoothing & Regularization Equivalence_: Connected `(N + 1)` additive smoothing in count tables to L2 weight decay (`W**2`) in Softmax log-linear models.

### 07 · Hugging Face Sentiment Analyzer (DistilBERT + Gradio + Transformers.js)

- **Pretrained Transformer Inference (`app.py`)**: Built an end-to-end sentiment analysis app using `distilbert/distilbert-base-uncased-finetuned-sst-2-english` via `AutoTokenizer` and `AutoModelForSequenceClassification` in `model.eval()` mode.
- **Multi-Sentence Batching, Padding & Truncation**: Splits newline-separated inputs into a single batch with `padding=True`, `truncation=True`, `max_length=512`, and `return_tensors="pt"`, tracking real token counts (`attention_mask.sum()`) vs. `padded_seq_length`.
- **Logits & Softmax Post-Processing**: Runs forward passes inside `with torch.no_grad():`, normalizes class scores with `torch.softmax(logits, dim=-1)`, and maps indices back to `NEGATIVE`/`POSITIVE` labels via `model.config.id2label`.
- **Gradio UI & HF Modality Reference (`pipelines.py`)**: Wrapped the inference function in `gr.Interface` (`gr.Textbox` $\to$ `gr.JSON`) with single-line and multi-line batch examples, and documented Transformer families and HF `pipeline()` modalities in `pipelines.py`.
- **Live Hugging Face Space (`hf-space/`)**: Deployed [`TheUzair9/Sentiment-Analyzer`](https://huggingface.co/spaces/TheUzair9/Sentiment-Analyzer) (`sdk: static`) running `Xenova/distilbert-base-uncased-finetuned-sst-2-english` directly in the browser with `@huggingface/transformers@4` (ONNX), supporting single and multi-line batch analysis with zero server cost.

### 08 · DevOps Chatbot (Docker, Nginx, HTTPS, Structured Logging & CI)

- **Containerization (`Dockerfile`s & `docker-compose.yml`)**: Upgraded Project 02 with a non-root FastAPI + `uv` image (`HEALTHCHECK` against `/health`), a multi-stage Next.js 16 `standalone` image (`pnpm`), and a 3-service Compose stack (`backend`, `frontend`, `nginx`) with health-gated startup and a persistent `chat_data` volume.
- **Nginx Reverse Proxy & Local HTTPS**: Single same-origin entry point routing `/` → Next.js (`:3000`) and `/api/` → FastAPI (`:8000`) with HTTP → HTTPS `301` redirect, TLS 1.2/1.3 (`mkcert` locally), security headers, `server_tokens off`, and `10r/m` rate limiting on `/api/chat`.
- **Structured JSON Logging & Tracing (`logging_config.py`, `main.py`)**: Replaced plain-text access logs with a zero-dependency JSON formatter capturing `timestamp`, `level`, `logger`, `request_id`, `method`, `path`, `status_code`, and `duration_ms`, paired with `X-Request-ID` propagation and lazy `GROQ_API_KEY` initialization.
- **Automated Testing & GitHub Actions CI**: Added mocked `pytest` endpoint tests (`tests/test_api.py`) and a path-filtered workflow (`.github/workflows/devops-chatbot-ci.yml`) running `ruff`, `pytest`, `eslint`, `next build`, and Docker Buildx validation on both images.
- **Cloud-Ready Blueprint (`render.yaml`)**: Updated Render config to `runtime: docker` with `healthCheckPath: /health` and monorepo build filters for production HTTPS deployment.

### 09 · RAG PDF Q&A (LangChain + Pinecone + Groq + Streamlit)

- **Ingestion & Chunking Pipeline (`ingest.py`)**: Extracts non-empty PDF pages directly with `pypdf` (skipping the sunset `langchain-community` wrapper), splits into overlapping chunks (`1000` chars / `200` overlap), embeds via Pinecone Inference (`llama-text-embed-v2`, `1024` dim), and upserts into a standard serverless Pinecone index with dimension/metric validation.
- **Namespace Isolation & Deterministic IDs**: Isolates each uploaded PDF in its own Pinecone namespace with deterministic chunk IDs (`{namespace}-chunk-{i}`), preventing cross-document leakage and making re-ingestion idempotent.
- **Grounded Retrieval & Similarity Score Gate (`query.py`)**: Performs cosine similarity search with scores, skips calling Groq when the top chunk falls below `min_score` (`0.20`), and enforces `[Page X]` citations with zero-hallucination fallback messaging.
- **Interactive Streamlit App (`app.py`)**: Sidebar PDF upload/indexing, namespace switcher with chunk counts, live `Top-K` and `Min similarity score` sliders, per-namespace chat history, expandable source snippets, and a `@st.dialog` delete confirmation modal.
- **Observability (Optional LangSmith)**: Verified end-to-end prompt/token/latency tracing on the AWS US region endpoint (`https://aws.api.smith.langchain.com`).

---

## 🛠️ Repository Tech Stack

- **Languages**: Python 3.11+, TypeScript, JavaScript
- **Data Science & ML**: PyTorch, Hugging Face `transformers`, Scikit-Learn, Pandas, NumPy, Matplotlib, Seaborn, Joblib, Graphviz, Jupyter / IPyKernel
- **Frameworks & Libraries**: FastAPI, Gradio, Streamlit, LangChain, Next.js 16, React 19, Tailwind CSS v4, Pydantic v2
- **AI / LLM Providers**: Groq Cloud API (LPU Inference Engine), Pinecone (Vector DB & Inference), LangSmith, Hugging Face Hub / Spaces, `Transformers.js` (ONNX)
- **DevOps & Testing**: Docker, Docker Compose, Nginx, `mkcert` (TLS/HTTPS), GitHub Actions, Ruff, Pytest
- **Package & Project Managers**: `uv` (Python), `pnpm` (Node.js)
- **Styling & Markdown**: Tailwind CSS, PostCSS, `react-markdown`, `remark-gfm`
- **Version Control & CI/CD**: Git, GitHub

---

## 🏃 Quick Start Guide

### Running the CLI Chatbot (`01-cli-chatbot`)

```bash
cd 01-cli-chatbot
python -m venv .venv
# On Windows: .venv\Scripts\activate | On macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env # Add your GROQ_API_KEY
python main.py
```

### Running the Web Chatbot (`02-web-chatbot`)

1. **Backend (FastAPI)**:

   ```bash
   cd 02-web-chatbot
   cp .env.example .env # Add your GROQ_API_KEY
   uv sync
   uv run fastapi dev
   # Backend runs on http://127.0.0.1:8000 (Swagger docs at /docs)
   ```

2. **Frontend (Next.js)**:
   ```bash
   cd 02-web-chatbot/frontend
   pnpm install
   pnpm run dev
   # Open http://localhost:3000 in your browser
   ```

### Running the Data Explorer Notebook (`03-data-explorer`)

```bash
cd 03-data-explorer
uv sync
uv run python -m ipykernel install --user --name=03-data-explorer --display-name "Python (03-data-explorer)"
# Open data_explorer.ipynb in your editor and select the "Python (03-data-explorer)" kernel
```

### Running the Micrograd Notebook (`05-micrograd`)

```bash
cd 05-micrograd
uv sync
uv run python -m ipykernel install --user --name 05-micrograd --display-name "Python (05-micrograd - 3.11)"
# Open micrograd.ipynb in your editor and select the "Python (05-micrograd - 3.11)" kernel
```

### Running the Makemore Notebook (`06-makemore`)

```bash
cd 06-makemore
uv sync
uv run python -m ipykernel install --user --name 06-makemore --display-name "Python (06-makemore - 3.11)"
# Open makemore.ipynb in your editor and select the "Python (06-makemore - 3.11)" kernel
```

### Running the Hugging Face Sentiment App (`07-hf-sentiment`)

```bash
cd 07-hf-sentiment
uv sync
uv run gradio app.py
# Open http://127.0.0.1:7860 in your browser
```

### Running the DevOps Chatbot Stack (`08-devops-chatbot`)

```bash
cd 08-devops-chatbot
cp .env.example .env # Add your GROQ_API_KEY
mkdir -p nginx/certs
mkcert -cert-file nginx/certs/localhost.pem -key-file nginx/certs/localhost-key.pem localhost 127.0.0.1
docker compose up --build -d
# Open https://localhost in your browser
```

### Running the RAG PDF Q&A App (`09-rag-pdf-qa`)

```bash
cd 09-rag-pdf-qa
cp .env.example .env # Add GROQ_API_KEY, GROQ_MODEL, PINECONE_API_KEY, PINECONE_INDEX_NAME
uv sync
uv run streamlit run app.py
# Upload a PDF in the sidebar, click "Index PDF", and ask questions
```

---

## 👨‍💻 Author & License

- **Author**: Mohd Uzair ([@TheUzair](https://github.com/TheUzair))
- **Repository**: [TheUzair/AI-Learning-Lab](https://github.com/TheUzair/AI-Learning-Lab)
- **License**: MIT
