from transformers import pipeline

# ============================================================================
# WHAT IS A TRANSFORMER?
# ============================================================================
# A Transformer is a neural network architecture built around "self-attention":
# instead of reading a sentence strictly one word at a time (like older RNNs),
# it looks at all tokens together and computes how strongly each token relates
# to every other token (e.g. knowing what "it" refers to in a sentence).
#
# Three main Transformer families:
#   1. Encoder-only (e.g. BERT, DistilBERT):
#      Reads the whole input bidirectionally -> best for understanding &
#      classification (sentiment, spam, embeddings).
#   2. Decoder-only (e.g. GPT, Llama, SmolLM):
#      Predicts the next token left-to-right -> best for text generation & chat.
#   3. Encoder-Decoder / Seq2Seq (e.g. BART, T5):
#      Reads an input sequence and generates a transformed output sequence ->
#      traditionally used for translation & summarization.
#
# Basic example: classify whether a review is positive or negative.
# ============================================================================

# ============================================================================
# WHAT IS pipeline() AND WHAT DOES IT DO?
# ============================================================================
# pipeline(task, model=...) is a 3-step wrapper around a Hub model:
#   1. Preprocessing : Converts raw input (text/image/audio) into tensors
#                      (for text: Tokenizer converts string -> token IDs).
#   2. Model Forward : Runs the PyTorch model to produce raw scores (logits).
#   3. Postprocessing: Applies softmax / argmax / decoding and returns clean
#                      Python dicts/lists instead of raw tensors.
#
# Other key details:
#   - First run downloads weights from huggingface.co into your local cache
#     (~/.cache/huggingface/hub); future runs load offline from disk.
#   - If you omit `model=...`, HF picks a default model (great for learning,
#     but always pin `model="..."` in real apps so defaults don't change).
#   - `device="cpu"` (default here) or `device=0` / `device="cuda"` for GPU.
# ============================================================================


# ----------------------------------------------------------------------------
# 1. TEXT PIPELINES
# ----------------------------------------------------------------------------

# text-classification (alias: "sentiment-analysis")
# Default model in transformers 5.26.0:
# distilbert/distilbert-base-uncased-finetuned-sst-2-english
classifier = pipeline(
    "text-classification",  # same as pipeline("sentiment-analysis")
    model="distilbert/distilbert-base-uncased-finetuned-sst-2-english",
)
print(classifier("This library makes ML deployment surprisingly clean."))
# -> [{'label': 'POSITIVE', 'score': 0.999...}]

# text-generation
# Predicts continuing tokens from a prompt (default in 5.26.0: HuggingFaceTB/SmolLM3-3B).
# Using a tiny model here if you want to test on CPU:
generator = pipeline("text-generation", model="HuggingFaceTB/SmolLM2-135M-Instruct")
print(generator("In one sentence, what is an API?", max_new_tokens=40))

# summarization (listed on site, NOT a separate pipeline task in transformers v5)
# In v5, prompt a text-generation model (or use AutoModelForSeq2SeqLM directly):
summarizer = pipeline("text-generation", model="HuggingFaceTB/SmolLM2-135M-Instruct")
article = "Transformers use self-attention to process tokens in parallel..."
print(summarizer(f"Summarize in one sentence:\n{article}", max_new_tokens=50))

# translation (listed on site, NOT a separate pipeline task in transformers v5)
# Same pattern in v5: instruct a text-generation model (or load a translation Seq2Seq model):
translator = pipeline("text-generation", model="HuggingFaceTB/SmolLM2-135M-Instruct")
print(translator("Translate English to French: Hello, how are you?", max_new_tokens=30))

# zero-shot-classification
# Classify text into ANY labels you invent at runtime (no task-specific training needed).
# Default model: facebook/bart-large-mnli
zero_shot = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
print(
    zero_shot(
        "Need help resetting my billing invoice.",
        candidate_labels=["billing", "technical support", "sales"],
    )
)

# feature-extraction
# Returns the hidden-state vector embeddings for text (used in search / RAG / similarity).
# Default model: distilbert/distilbert-base-cased
extractor = pipeline("feature-extraction", model="distilbert/distilbert-base-cased")
vectors = extractor("Hello world")  # shape: [1, num_tokens, 768]


# ----------------------------------------------------------------------------
# 2. IMAGE PIPELINES
# ----------------------------------------------------------------------------

# image-to-text (listed on site, superseded in transformers v5 by "image-text-to-text")
# See Multimodal section below for the v5 replacement.

# image-classification
# Predicts what object/scene is in an image (takes file path, URL, or PIL.Image).
# Default model: google/vit-base-patch16-224
img_clf = pipeline("image-classification", model="google/vit-base-patch16-224")
print(img_clf("photo.jpg"))
# -> [{'label': 'golden retriever', 'score': 0.94}, ...]

# object-detection
# Finds objects AND returns bounding boxes (`xmin`, `ymin`, `xmax`, `ymax`).
# Default model: facebook/detr-resnet-50
detector = pipeline("object-detection", model="facebook/detr-resnet-50")
print(detector("street.jpg"))
# -> [{'score': 0.99, 'label': 'car', 'box': {'xmin': ..., 'ymin': ..., ...}}]


# ----------------------------------------------------------------------------
# 3. AUDIO PIPELINES
# ----------------------------------------------------------------------------

# automatic-speech-recognition (ASR / Speech-to-Text)
# Transcribes spoken audio (.wav / .mp3 / numpy array) into text.
# Default model: facebook/wav2vec2-base-960h
asr = pipeline("automatic-speech-recognition", model="facebook/wav2vec2-base-960h")
print(asr("speech.wav"))
# -> {'text': 'HELLO WORLD'}

# audio-classification
# Labels an audio clip (e.g. speech commands, genre, environmental sound).
# Default model: superb/wav2vec2-base-superb-ks
audio_clf = pipeline("audio-classification", model="superb/wav2vec2-base-superb-ks")
print(audio_clf("clip.wav"))

# text-to-speech (alias for "text-to-audio" in transformers 5.26.0)
# Converts text into a playable audio waveform + sampling_rate.
# Default model: suno/bark-small
tts = pipeline("text-to-speech", model="suno/bark-small")
speech = tts("Hello from Hugging Face!")
# -> {'audio': array(...), 'sampling_rate': 24000}


# ----------------------------------------------------------------------------
# 4. MULTIMODAL PIPELINES
# ----------------------------------------------------------------------------

# image-text-to-text (Vision-Language Model; also replaces old "image-to-text")
# Takes BOTH an image and a text prompt, and generates a text answer.
# Default model in 5.26.0: Qwen/Qwen3-VL-2B-Instruct
vlm = pipeline("image-text-to-text", model="Qwen/Qwen3-VL-2B-Instruct")
messages = [
    {
        "role": "user",
        "content": [
            {"type": "image", "url": "https://example.com/chart.png"},
            {"type": "text", "text": "What does this chart show?"},
        ],
    }
]
print(vlm(text=messages, max_new_tokens=60))