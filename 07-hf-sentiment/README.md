---
title: Sentiment Analyzer
emoji: 🐠
colorFrom: green
colorTo: blue
sdk: gradio
sdk_version: 6.33.0
python_version: "3.11"
app_file: app.py
pinned: false
license: mit
---

# Project 7: Hugging Face Sentiment Analyzer (Gradio + HF Spaces)

> A Gradio sentiment analysis web app powered by Hugging Face `transformers` (`distilbert/distilbert-base-uncased-finetuned-sst-2-english`) and PyTorch, demonstrating tokenization, multi-sentence batching, padding, truncation, raw logits, and softmax inference — deployed live to Hugging Face Spaces.

Live Space: **[TheUzair9/Sentiment-Analyzer](https://huggingface.co/spaces/TheUzair9/Sentiment-Analyzer)**

---

## 📌 Project Overview

In Project 06 (`06-makemore`), we built character-level tokenization, logits, and Softmax from scratch in PyTorch. In Project 07 (`07-hf-sentiment`), we bridge into the **Hugging Face ecosystem** using pretrained Transformer models and ship a public interactive demo.

Rather than relying purely on `pipeline()` as a black box, [`app.py`](app.py) explicitly implements the full inference flow with `AutoTokenizer` and `AutoModelForSequenceClassification` so single-sentence inputs and multi-sentence (newline-separated) batches are processed in a single forward pass.

---

## 🧠 Inference Architecture (`app.py`)

```mermaid
flowchart LR
    A["Input Text<br/>(1 line or N lines)"] --> B["AutoTokenizer<br/>padding=True, truncation=True, max_length=512"]
    B --> C["PyTorch Tensors<br/>input_ids & attention_mask [B, L]"]
    C --> D["DistilBERT (SST-2)<br/>torch.no_grad() -> logits [B, 2]"]
    D --> E["torch.softmax(logits, dim=-1)<br/>NEGATIVE / POSITIVE scores"]
    E --> F["Gradio UI<br/>gr.JSON predictions + token batch info"]
```

1. **Startup Load (`MODEL_NAME`)**: Loads `AutoTokenizer` and `AutoModelForSequenceClassification` (`distilbert/distilbert-base-uncased-finetuned-sst-2-english`) once at startup in `model.eval()` mode.
2. **Multi-Sentence Batching**: Splits non-empty lines into `sentences` so users can submit either a single sentence or multiple lines as one batch.
3. **Padding & Truncation**: Pads shorter sequences in a batch to the longest sequence (`padding=True`) using `attention_mask` (`1` = real token, `0` = `[PAD]`) and safely caps inputs at `max_length=512` (`truncation=True`).
4. **Logits & Softmax**: Computes `logits` under `with torch.no_grad():`, normalizes across the class axis (`dim=-1`) via `torch.softmax`, and maps class IDs using `model.config.id2label`.

---

## 📁 Project Files

| File | Purpose |
| :--- | :--- |
| [`app.py`](app.py) | Main Gradio sentiment analysis application (batch tokenization, DistilBERT inference, `gr.Interface`) |
| [`requirements.txt`](requirements.txt) | Runtime dependencies (`transformers`, `torch`, `gradio`) for Hugging Face Spaces |
| [`pyproject.toml`](pyproject.toml) | `uv` project configuration (`Python >= 3.11`) |
| [`pipelines.py`](pipelines.py) | Commented reference notes covering Transformer families and Hugging Face `pipeline()` modalities |

---

## 🏃 Local Setup & Run

### Prerequisites
- [`uv`](https://docs.astral.sh/uv/) and Python 3.11+

### Run locally
```bash
cd 07-hf-sentiment
uv sync
uv run gradio app.py
```
Open `http://127.0.0.1:7860` in your browser. (`uv run gradio app.py` watches `app.py` for hot reload.)

---

## 🎯 Implementation Checklist

- [x] **Environment & `uv` Setup** (`pyproject.toml`, Python 3.11, `transformers`, `torch`, `gradio`)
- [x] **HF `pipeline()` & Modality Exploration** (`pipelines.py` reference notes)
- [x] **End-to-End Inference Pipeline (`app.py`)** (`AutoTokenizer`, batching, `padding=True`, `truncation=True`, `torch.no_grad()`, `torch.softmax`)
- [x] **Gradio Web Interface** (`gr.Textbox` input, `gr.JSON` batch & confidence output, single & multi-line examples)
- [x] **Uploaded to Hugging Face Spaces** ([`TheUzair9/Sentiment-Analyzer`](https://huggingface.co/spaces/TheUzair9/Sentiment-Analyzer) — `sdk: gradio`, `cpu-basic` requested)
- [ ] **Space Runtime Live** _(Paused by Hugging Face account quota: `cpu-basic limit=0` — awaiting quota unlock + restart)_
