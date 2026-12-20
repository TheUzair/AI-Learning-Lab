# Project 7: Hugging Face Sentiment Analyzer (Gradio + HF Spaces)

> A sentiment analysis app powered by Hugging Face DistilBERT (`distilbert-base-uncased-finetuned-sst-2-english`) — built both locally in **Python (`transformers` + PyTorch + Gradio)** and deployed live to **Hugging Face Spaces** as a zero-cost in-browser **`Transformers.js` (ONNX)** static Space.

- Live Space: **[TheUzair9/Sentiment-Analyzer](https://huggingface.co/spaces/TheUzair9/Sentiment-Analyzer)** (`https://theuzair9-sentiment-analyzer.static.hf.space`)

---

## 📌 Project Overview

In Project 06 (`06-makemore`), we built character-level tokenization, logits, and Softmax from scratch in PyTorch. In Project 07 (`07-hf-sentiment`), we bridge into the **Hugging Face ecosystem** using pretrained Transformer models and ship a public interactive demo.

1. **Local Python + Gradio App ([`app.py`](app.py))**: Explicitly implements the full inference flow behind `pipeline()` using `AutoTokenizer` and `AutoModelForSequenceClassification` so single-sentence inputs and multi-sentence (newline-separated) batches run in a single forward pass.
2. **Live HF Static Space ([`hf-space/`](hf-space/))**: Because Hugging Face now requires PRO or paid credits for `cpu-basic` containers and Inference Providers on new free accounts, [`hf-space/index.html`](hf-space/index.html) runs `Xenova/distilbert-base-uncased-finetuned-sst-2-english` directly in the visitor's browser via `@huggingface/transformers` (`Transformers.js` + ONNX) on a free `sdk: static` Space.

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
| [`app.py`](app.py) | Local Gradio sentiment analysis app (`AutoTokenizer`, batching, PyTorch inference, `gr.Interface`) |
| [`hf-space/index.html`](hf-space/index.html) | Live HF Static Space UI running `Transformers.js` (`@huggingface/transformers@4`) in-browser |
| [`hf-space/style.css`](hf-space/style.css) | Styling for the HF Static Space |
| [`hf-space/README.md`](hf-space/README.md) | Hugging Face Space metadata (`sdk: static`) |
| [`pipelines.py`](pipelines.py) | Commented reference notes covering Transformer families and Hugging Face `pipeline()` modalities |
| [`pyproject.toml`](pyproject.toml) | `uv` project configuration (`Python >= 3.11`) |
| [`requirements.txt`](requirements.txt) | Python dependencies (`transformers`, `torch`, `gradio==6.33.0`) |

---

## 🏃 Local Setup & Run

### Prerequisites
- [`uv`](https://docs.astral.sh/uv/) and Python 3.11+

### Run the Python + Gradio app locally
```bash
cd 07-hf-sentiment
uv sync
uv run gradio app.py
```
Open `http://127.0.0.1:7860` in your browser. (`uv run gradio app.py` watches `app.py` for hot reload.)

### Deploy / update the live HF Static Space
```bash
cd 07-hf-sentiment
hf upload TheUzair9/Sentiment-Analyzer hf-space . --type space
```

---

## 🎯 Implementation Checklist

- [x] **Environment & `uv` Setup** (`pyproject.toml`, Python 3.11, `transformers`, `torch`, `gradio`)
- [x] **HF `pipeline()` & Modality Exploration** (`pipelines.py` reference notes)
- [x] **End-to-End Inference Pipeline (`app.py`)** (`AutoTokenizer`, batching, `padding=True`, `truncation=True`, `torch.no_grad()`, `torch.softmax`)
- [x] **Gradio Web Interface** (`gr.Textbox` input, `gr.JSON` batch & confidence output, single & multi-line examples)
- [x] **Live Deployment on Hugging Face Spaces** ([`TheUzair9/Sentiment-Analyzer`](https://huggingface.co/spaces/TheUzair9/Sentiment-Analyzer) running `sdk: static` + `Transformers.js` ONNX in-browser)
