# Project 6: Makemore — Character-Level Bigram Language Model

> A from-scratch reproduction of Andrej Karpathy's `makemore` (Part 1) — building, visualizing, evaluating, and training character-level autoregressive language models in PyTorch using both statistical bigram counting and a differentiable single-layer neural network.

Reference: [Neural Networks: Zero to Hero — Lecture 2 (The spelled-out intro to language modeling: building makemore)](https://www.youtube.com/watch?v=PaCmpygFfXo)

---

## 📌 Project Overview

In Project 05 (`05-micrograd`), we built scalar backpropagation from scratch. In Project 06 (`06-makemore`), we step up to **tensorized PyTorch**, **probability distributions**, **categorical sampling**, and **maximum likelihood estimation (MLE)** to generate plausible new human names character-by-character from `names.txt`.

We implement the exact same Bigram language model in **two fundamentally different ways** and prove they converge to the same solution:
1. **Statistical Count-Based Bigram Model**: Tally all 2-character transitions $(ch_1, ch_2)$ into a $27 \times 27$ frequency tensor $N$, normalize rows into a conditional probability matrix $P$, and sample next characters autoregressively.
2. **Single-Layer Neural Network Bigram Model**: Encode characters as 27-dimensional one-hot vectors, pass them through a trainable $27 \times 27$ weight matrix $W$ (`logits = xenc @ W`), apply Softmax, and optimize the weights via **Negative Log Likelihood (NLL) loss + L2 regularization** using PyTorch autograd and gradient descent.

---

## 📊 Dataset Exploration (`names.txt`)

- **Total names**: `32,033`
- **Sample names**: `['emma', 'olivia', 'ava', 'isabella', 'sophia', 'charlotte', 'mia', 'amelia', 'harper', 'evelyn']`
- **Character length bounds**: Min = `2`, Max = `15`
- **Vocabulary (`27` tokens)**: Special start/end boundary token `'.'` mapped to index `0`, plus `'a'`–`'z'` mapped to indices `1`–`26` (`stoi` / `itos`).
- **Total bigram training examples**: `228,146` `(input, target)` pairs across all names wrapped as `['.'] + list(w) + ['.']`.

### Most Frequent Bigrams Observed
| Bigram | Count | Meaning |
| :--- | :--- | :--- |
| `('n', '<E>')` | `6,763` | Names most commonly end with `'n'` |
| `('a', '<E>')` | `6,640` | Second most common ending `'a'` |
| `('a', 'n')` | `5,438` | Most common mid-word transition `'an'` |
| `('<S>', 'a')` | `4,410` | Most common starting letter `'a'` |
| `('e', '<E>')` | `3,983` | Third most common ending `'e'` |

---

## 🧠 Core Architecture & Implementation

### 1. Approach A — Statistical Bigram Probability Table (`N` $\to$ `P`)

```mermaid
flowchart LR
    A["names.txt<br/>(32,033 words)"] --> B["Wrap with '.'<br/>['.', 'e', 'm', 'm', 'a', '.']"]
    B --> C["27x27 Count Matrix N<br/>N[ix1, ix2] += 1"]
    C --> D["Add-1 Smoothing<br/>(N + 1).float()"]
    D --> E["Row Normalization<br/>P /= P.sum(1, keepdim=True)"]
    E --> F["Autoregressive Sampling<br/>torch.multinomial(P[idx])"]
```

- **From Python `dict` to PyTorch `Tensor`**: First explored counts in a dictionary `b[(ch1, ch2)]`, then moved to a 2D `torch.int32` tensor `N` of shape `[27, 27]` for fast indexing and heatmap rendering (`plt.imshow(N, cmap='Blues')`).
- **Model Smoothing (`N + 1`)**: Adding `1` to every cell ensures no bigram has probability `0.0`, preventing $-\log(0) = \infty$ during likelihood evaluation on unseen pairs (such as `'jq'` in `"adnrejq"`).
- **Broadcasting & Row Normalization**: `P.sum(1, keepdim=True)` sums across columns (`dim=1`) while keeping the 2D shape `[27, 1]` so PyTorch broadcasts `[27, 27] / [27, 1]` row-wise cleanly.

---

### 2. Approach B — Differentiable Single-Layer Neural Network (`W`)

```mermaid
flowchart LR
    X["xs (N,)<br/>Token Indices"] --> OH["F.one_hot(xs, 27).float()<br/>xenc: [N, 27]"]
    OH --> MM["logits = xenc @ W<br/>W: [27, 27] -> [N, 27]"]
    MM --> EXP["counts = logits.exp()<br/>(Positive unnormalized counts)"]
    EXP --> SM["probs = counts / counts.sum(1, keepdim=True)<br/>(Softmax probabilities)"]
    SM --> LOSS["NLL + L2 Reg Loss<br/>-probs[arange(N), ys].log().mean() + 0.01*(W**2).mean()"]
    LOSS --> BG["W.grad = None -> loss.backward()<br/>W.data += -50 * W.grad"]
    BG -.->|100 Steps| OH
```

- **Why One-Hot + Matrix Multiply = Table Lookup**: Multiplying a one-hot row vector $x_{\text{enc}}[i]$ (which has `1.0` at column $k$ and `0.0` elsewhere) by $W$ (`xenc @ W`) plucks out the $k$-th row of $W$. Thus, each row of $W$ learns the log-counts for the character at index $k$.
- **Manual Softmax**: Exponentiating logits (`logits.exp()`) converts raw real-valued scores $(-\infty, +\infty)$ into strictly positive pseudo-counts $(0, +\infty)$, and dividing each row by its sum normalizes them into valid probabilities summing to `1.0`.
- **Regularization as Smoothing**: Adding `0.01 * (W**2).mean()` pulls weights toward `0.0` (which pushes `exp(W)` toward uniform `1.0`), playing the exact same mathematical role as `(N + 1)` additive smoothing in the count model.

---

## 🧰 PyTorch Primitives & Mathematical Concepts Introduced

| Primitive / Concept | Purpose in `makemore.ipynb` | Related Functions / Companions |
| :--- | :--- | :--- |
| **`torch.Generator().manual_seed(2147483647)`** | Creates an isolated, reproducible pseudorandom number generator (PRNG) state passed via `generator=g` | `torch.manual_seed()` (global seed), `g.initial_seed()`, `g.get_state()` / `g.set_state()` |
| **`torch.multinomial(p, num_samples=1, replacement=True, generator=g)`** | Draws random integer indices from a categorical probability distribution `p` (higher probability $\to$ drawn more often) | `torch.rand()` (uniform $[0, 1)$), `torch.randn()` (standard normal $\mathcal{N}(0, 1)$), `torch.randint()` |
| **`.item()`** | Extracts a plain Python `int`/`float` scalar from a 0-D or 1-element tensor (used for `itos[idx]`, `plt.text`, and logging loss) | `.tolist()` (multi-element tensor to Python list), `.nelement()` / `.numel()` (total element count) |
| **`tensor.sum(dim=1, keepdim=True)`** | Sums across columns per row while preserving rank (`[27, 1]`) for safe element-wise division broadcasting | `.mean()`, `.max()`, `.argmax()`, `.squeeze()` / `.unsqueeze()` |
| **`F.one_hot(xs, num_classes=27).float()`** | Turns integer indices into sparse binary float vectors (`float32`) compatible with matrix multiplication against `W` | `torch.nn.Embedding` (equivalent direct index lookup without materializing one-hot zeros) |
| **`@` (Matrix Multiplication)** | Computes all neuron dot products in parallel: `[N, 27] @ [27, 27] -> [N, 27]` | `torch.matmul()`, `torch.mm()` (2D only), `(a * b).sum()` (element-wise single dot product) |
| **Vectorized Indexing `probs[torch.arange(num), ys]`** | Selects the predicted probability of the true target token `ys[i]` for every example `i` simultaneously | `F.cross_entropy(logits, ys)` (fused, numerically stable Softmax + NLL) |
| **Autograd (`requires_grad=True`, `W.grad = None`, `loss.backward()`)** | Automatically differentiates the scalar loss with respect to all `729` weights in `W` (`27 x 27`) | `W.grad.zero_()` (in-place zeroing), `with torch.no_grad():` (disable tracking during inference/update) |

---

## 📈 Experimental Results & Model Equivalence

### 1. Loss & Likelihood Benchmarks

| Experiment | Scope | Metric Observed |
| :--- | :--- | :--- |
| **Rare/unseen bigram probe (`"adnrejq"`)** | `P = (N+1) / sum` | `log_likelihood = -34.8566`, `nll = 34.8566`, avg NLL = **`4.3571`** |
| **Count-Based Bigram Model** | Full `names.txt` (`228,146` bigrams, `+1` smoothing) | Avg NLL = **`2.4546`** |
| **Single-word Neural Net (`"emma"`)** | 5 bigrams (`.e`, `em`, `mm`, `ma`, `a.`), untrained `W` | Initial avg NLL = **`3.7693`** |
| **Full Neural Net — Step 0** | `228,146` bigrams (`lr=50`, L2 `0.01`) | Loss = `3.7686` |
| **Full Neural Net — Step 10** | `228,146` bigrams | Loss = `2.6965` |
| **Full Neural Net — Step 50** | `228,146` bigrams | Loss = `2.5099` |
| **Full Neural Net — Step 99** | `228,146` bigrams | Loss = **`2.4901`** |

> **Result:** The gradient-trained neural network converges from `3.7686` down to `2.4901`, closely matching the theoretical count-based optimum (`2.4546`) — confirming that a 1-layer linear + Softmax network trained on NLL recovers the empirical bigram statistics.

### 2. Generated Name Samples (Seed `2147483647`)

| Sample # | Count-Based Bigram Model (`P`) | Trained Neural Net (`W`, 100 steps) |
| :--- | :--- | :--- |
| **1** | `cexze.` | `cexze.` |
| **2** | `momasurailezitynn.` | `momasurailezityha.` |
| **3** | `konimittain.` | `konimittain.` |
| **4** | `llayn.` | `llayn.` |
| **5** | `ka.` | `ka.` |

---

## 💡 Key Engineering Insights & Gotchas Solved

1. **`itos` Off-by-One Dictionary Inversion**
   - *Bug*: Building `itos = {i:s for i, s in enumerate(chars)}` mapped `0 -> 'a'` and omitted `'.'` / index `26`, shifting every decoded character and risking `KeyError: 26`.
   - *Fix*: Invert `stoi` directly: `itos = {i:s for s, i in stoi.items()}` so `0 -> '.'`, `1 -> 'a'`, ..., `26 -> 'z'`.

2. **`plt.text` Positional Argument Trap (`TypeError: 'str' object is not a mapping`)**
   - *Bug*: Calling `plt.text(j, i, N[i, j].item(), chstr, ...)` passed `chstr` into the 4th positional parameter (`fontdict`, which expects a `dict`).
   - *Fix*: Pass only `(j, i, N[i, j].item(), ...)` since `chstr` was already plotted on the preceding line.

3. **Jupyter Cell Output Display Rule (`(5, 27)` instead of `(5, 1)`)**
   - *Bug*: Putting `xenc` on the last line after `xenc @ W` caused Jupyter to discard the unassigned `(5, 1)` matrix multiplication result and display the final expression `xenc` (`(5, 27)`).
   - *Fix*: Keep `xenc @ W` as the final expression (or assign to a variable and inspect/print it).

4. **Sampling Loop Indentation (`ka.` instead of 5 names)**
   - *Bug*: Placing `print(''.join(out))` unindented outside `for i in range(5):` ran all 5 iterations silently, overwriting `out` each time and only printing the 5th sample (`ka.`).
   - *Fix*: Indent `    print(''.join(out))` inside the `for i in range(5):` loop so all 5 generated names print.

5. **Why `keepdim=True` Matters for Broadcasting**
   - Calling `P.sum(1)` without `keepdim=True` collapses `[27, 27]` into a 1D tensor `[27]`, which aligns along columns instead of rows when dividing `[27, 27] / [27]` — silently normalizing columns instead of rows! Passing `keepdim=True` preserves `[27, 1]` so every row sums to `1.0`.

---

## 👥 Setup & Reproduction Instructions

If you have cloned this repository and want to run `makemore.ipynb`:

### Prerequisites
- Install [`uv`](https://docs.astral.sh/uv/):
  - **Windows (PowerShell):** `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
  - **macOS / Linux:** `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Python 3.11 (`uv` manages this automatically via `.python-version`).

### Step 1: Navigate to the project directory
```powershell
cd 06-makemore
```

### Step 2: Install dependencies
```powershell
uv sync
```

### Step 3: Register the Jupyter kernel
```powershell
uv run python -m ipykernel install --user --name 06-makemore --display-name "Python (06-makemore - 3.11)"
```

### Step 4: Download `names.txt` (if not already present)
```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/karpathy/makemore/master/names.txt" -OutFile "names.txt"
```

### Step 5: Run the Notebook
1. Open `06-makemore/makemore.ipynb` in VS Code or Jupyter.
2. Select kernel **`Python (06-makemore - 3.11)`**.
3. Run all cells from top to bottom.

---

## 🎯 Implementation Roadmap

- [x] **Part 1: Bigram Language Model (`makemore.ipynb`)**
  - [x] Dataset inspection & character vocabulary mapping (`stoi` / `itos`)
  - [x] Bigram frequency table (`dict` $\to$ `27x27` PyTorch tensor `N`) & heatmap visualization
  - [x] Row normalization, broadcasting (`keepdim=True`), and add-1 smoothing
  - [x] Deterministic sampling via `torch.Generator` & `torch.multinomial`
  - [x] Likelihood / Negative Log Likelihood (NLL) loss evaluation
  - [x] One-hot neural network (`F.one_hot`, `xenc @ W`, manual Softmax)
  - [x] Vectorized NLL + L2 regularization & 100-step gradient descent optimization
  - [x] Neural net sampling & parity comparison against count-based model

### Optional Extensions
- [ ] **Part 2: Multilayer Perceptron (MLP) Language Model** _(Bengio et al. 2003 — character embeddings, hidden `tanh` layer, train/val/test splits)_
- [ ] **Part 3: Activations, Gradients & BatchNorm** _(Kaiming init, batch normalization, diagnostic plots)_
- [ ] **Part 4: WaveNet / Dilated Causal Convolutions** _(Hierarchical context mixing)_

---

## 🚀 Next Milestone

With the Bigram language model complete, the next project in the repository roadmap is:
👉 **[Project 07: Hugging Face Sentiment](../07-hf-sentiment/)** — Building a Gradio sentiment analyzer using `transformers` `pipeline()` and deploying to Hugging Face Spaces.
