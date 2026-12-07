import gradio as gr
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# ==============================================================================
# 1. STARTUP: LOAD TOKENIZER & MODEL ONCE
# ==============================================================================
# Under the hood, pipeline("sentiment-analysis") wraps two objects:
#   - AutoTokenizer: converts raw strings -> token IDs + attention masks
#   - AutoModelForSequenceClassification: predicts class scores (logits)
# Loading them once here at the top avoids reloading ~260 MB on every click.
MODEL_NAME = "distilbert/distilbert-base-uncased-finetuned-sst-2-english"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
model.eval()  # Put model in inference mode (disables training behaviors like dropout)


def analyze_sentiment(text: str) -> dict:
    """Analyze one sentence or multiple sentences (one per line) in a single batch."""
    # Split input by newline so users can test either 1 sentence or a multi-sentence batch.
    sentences = [line.strip() for line in text.splitlines() if line.strip()]
    if not sentences:
        return {"message": "Enter at least one sentence."}

    # ==========================================================================
    # 2. TOKENIZATION (WITH BATCHING, PADDING & TRUNCATION)
    # ==========================================================================
    # A PyTorch tensor must be rectangular (every row needs the exact same length).
    # - padding=True       : Pads shorter sentences with [PAD] (ID 0) to match the
    #                        longest sentence in this batch.
    # - truncation=True    : Cuts off any sentence longer than max_length (512 tokens
    #                        is DistilBERT's limit) instead of crashing.
    # - return_tensors="pt": Returns PyTorch tensors (`input_ids` & `attention_mask`).
    inputs = tokenizer(
        sentences,
        padding=True,
        truncation=True,
        max_length=512,
        return_tensors="pt", # Without return_tensors, tokenizer(...) returns plain Python lists ([[101, 2003, ...], [101, 7929, ...]]). PyTorch models (model(**inputs)) only work on torch.Tensor objects, not Python lists — so return_tensors="pt" converts input_ids and attention_mask directly into PyTorch tensors
    )

    # `attention_mask` has 1 for real tokens and 0 for [PAD] tokens so the model
    # ignores padding when computing self-attention.
    # inputs["input_ids"] is a 2D matrix of token IDs:
    # Rows (dimension 0): number of sentences (batch_size)
    # Columns (dimension 1): token length of each row after padding/truncation (padded_leng)
    # For a 3-sentence example (16, 16, and 4 tokens):
    # inputs["input_ids"].shape  ->  torch.Size([3, 16])
    # Row 0 (16 real tokens): [101, 1045, 1005, 2310, ..., 102]
    # Row 1 (16 real tokens): [101, 1996, 20697, ..., 102]
    # Row 2 (4 real + 12 pad):[101, 7929, 1012, 102, 0, 0, ..., 0]
    # Unpacking .shape into batch_size, padded_length simply gives batch_size = 3 and padded_length = 16.
  
    batch_size, padded_length = inputs["input_ids"].shape

    # ==========================================================================
    # 3. MODEL INFERENCE (FORWARD PASS WITHOUT GRADIENTS)
    # ==========================================================================
    # `torch.no_grad()` skips gradient tracking (faster + less RAM during inference).
    # `**inputs` unpacks `input_ids` and `attention_mask` as keyword arguments.
    with torch.no_grad():
        logits = model(**inputs).logits  # Raw unnormalized scores, shape: [batch_size, 2]

    # ==========================================================================
    # 4. POST-PROCESSING (LOGITS -> PROBABILITIES -> LABELS)
    # ==========================================================================
    # Softmax turns raw logits into probabilities that sum to 1.0 across classes.
    probs = torch.softmax(logits, dim=-1)

    predictions = []
    for i, sentence in enumerate(sentences):
        # Convert the 2 class probabilities into a clean {label: confidence} dict
        scores = {
            model.config.id2label[idx]: round(probs[i, idx].item(), 4)
            for idx in range(probs.shape[1])
        }
        top_label = max(scores, key=scores.get)

        predictions.append(
            {
                "text": sentence,
                "label": top_label,
                "confidence": scores[top_label],
                "scores": scores,
                # Shows real token count vs. padded batch width
                "real_tokens": int(inputs["attention_mask"][i].sum().item()),
            }
        )

    return {
        "batch_size": batch_size,
        "padded_seq_length": padded_length,
        "predictions": predictions,
    }


# ==============================================================================
# 5. GRADIO WEB UI
# ==============================================================================
demo = gr.Interface(
    fn=analyze_sentiment,
    inputs=gr.Textbox(
        lines=4,
        placeholder="Enter one sentence, or multiple sentences (one per line)...",
        label="Input Text (1 sentence per line for batching)",
    ),
    outputs=gr.JSON(label="Predictions & Token Batch Info"),
    title="Sentiment Analyzer (DistilBERT)",
    description=(
        "Demonstrates tokenization, multi-sentence batching, padding, truncation, "
        "raw logits, and softmax probabilities."
    ),
    examples=[
        ["I've been waiting for a HuggingFace course my whole life."],
        [
            "I've been waiting for a HuggingFace course my whole life.\n"
            "The deployment failed three times and the logs are unhelpful.\n"
            "Ok."
        ],
    ],
)

if __name__ == "__main__":
    demo.launch()
