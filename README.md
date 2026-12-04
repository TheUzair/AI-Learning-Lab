# 🧪 AI Learning Lab

A structured, hands-on journey toward AI Engineering — progressing from core Python fundamentals to full-stack AI applications, neural network architectures, and deep learning models.

---

## 🗺️ Project Roadmap

| #      | Project                                                  | Description                                                                                | Tech Stack                                               | Status       |
| :----- | :------------------------------------------------------- | :----------------------------------------------------------------------------------------- | :------------------------------------------------------- | :----------- |
| **00** | [**Setup & Python Basics**](00-setup-and-python-basics/) | Tooling setup, modern environment configuration, and Python fundamentals                   | Python, VS Code, Git                                     | **Complete** |
| **01** | [**CLI Chatbot**](01-cli-chatbot/)                       | Interactive terminal chatbot with conversation memory and LLM integration                  | Python, Groq API, `python-dotenv`                        | **Complete** |
| **02** | [**Web Chatbot**](02-web-chatbot/)                       | Full-stack conversational AI with dark glassmorphic UI, streaming feedback & rich markdown | FastAPI, Next.js 16, React 19, Tailwind v4, Groq LPU, UV | **Complete** |
| **03** | [**Data Explorer**](03-data-explorer/)                   | Exploratory data analysis, visualization, and preprocessing for ML datasets                | Pandas, NumPy, Matplotlib, Seaborn, Scikit-Learn         | **Complete** |
| **04** | [**ML API**](04-ml-api/)                                 | Training classical machine learning models and deploying prediction endpoints              | Scikit-Learn, FastAPI, Docker                            | **Complete** |
| **05** | [**Micrograd**](05-micrograd/)                           | Building an autograd engine and neural network framework from scratch                      | Pure Python, Math, Backpropagation, PyTorch, Graphviz    | **Complete** |
| **06** | [**Makemore**](06-makemore/)                             | Character-level language model implementation (Bigram, MLP, RNN, Transformer)              | PyTorch, Neural Networks                                 | _Planned_    |
| **07** | [**Hugging Face Sentiment**](07-hf-sentiment/)           | Fine-tuning and deploying transformer models for NLP sentiment analysis                    | Transformers, Hugging Face, PyTorch                      | _Planned_    |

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

---

## 🛠️ Repository Tech Stack

- **Languages**: Python 3.11+, TypeScript, JavaScript
- **Data Science & ML**: PyTorch, Scikit-Learn, Pandas, NumPy, Matplotlib, Seaborn, Joblib, Graphviz, Jupyter / IPyKernel
- **Frameworks & Libraries**: FastAPI, Next.js 16, React 19, Tailwind CSS v4, Pydantic v2
- **AI / LLM Providers**: Groq Cloud API (LPU Inference Engine)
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

---

## 👨‍💻 Author & License

- **Author**: Mohd Uzair ([@TheUzair](https://github.com/TheUzair))
- **Repository**: [TheUzair/AI-Learning-Lab](https://github.com/TheUzair/AI-Learning-Lab)
- **License**: MIT
