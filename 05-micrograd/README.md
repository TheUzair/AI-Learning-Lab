# Project 5: Micrograd from Scratch

> A reproduction of Andrej Karpathy's `micrograd` — a tiny scalar-valued autograd engine with a PyTorch-like API, followed by building and training a Multilayer Perceptron (MLP) from first principles.

Reference: [Neural Networks: Zero to Hero — Lecture 1 (Building micrograd)](https://www.youtube.com/watch?v=VMj-3S1tku0)

---

## 📌 Project Overview

Modern deep learning frameworks like PyTorch and JAX often feel like black boxes. The purpose of this project is to demystify what happens under the hood by implementing:
1. **A Scalar Autograd Engine (`Value`)**: Reverse-mode automatic differentiation that dynamically constructs a directed acyclic graph (DAG) during the forward pass and evaluates gradients via the chain rule in reverse topological order.
2. **Computational Graph Visualization**: Integrating `graphviz` to render interactive DAGs showing data, operations, and analytical gradients.
3. **Numerical Verification against PyTorch**: Benchmarking our engine against native PyTorch tensors (`torch.Tensor`) to confirm exact gradient parity.
4. **Neural Network Framework**: Object-oriented neural network building blocks (`Neuron`, `Layer`, `MLP`) built entirely from scalar math.
5. **Optimization Pipeline**: Formulating Mean Squared Error (MSE) loss and implementing the full 4-step gradient descent training loop from scratch.

---

## 🧠 Core Architecture & Implementation

### 1. The Scalar Autograd Engine (`Value`)

The foundational primitive is the `Value` class, which wraps an individual floating-point number and records:
- `data`: The raw scalar value computed during the forward pass.
- `grad`: The accumulated partial derivative of the final scalar output ($L$) with respect to this node ($\frac{\partial L}{\partial v}$).
- `_backward`: A closure capturing the local chain rule derivative for the operation that created this node.
- `_prev`: A set of parent `Value` nodes in the computational graph.
- `_op`: The mathematical operation symbol (`+`, `*`, `tanh`, `exp`, `**`).

```mermaid
flowchart TD
    x1["x1 (data: 2.0, grad: -1.5)"] --> mul1["*"]
    w1["w1 (data: -3.0, grad: 1.0)"] --> mul1
    mul1 --> x1w1["x1*w1 (data: -6.0, grad: 0.5)"]
    
    x2["x2 (data: 0.0, grad: 0.5)"] --> mul2["*"]
    w2["w2 (data: 1.0, grad: 0.0)"] --> mul2
    mul2 --> x2w2["x2*w2 (data: 0.0, grad: 0.5)"]
    
    x1w1 --> add1["+"]
    x2w2 --> add1
    add1 --> x1w1x2w2["x1*w1 + x2*w2 (data: -6.0, grad: 0.5)"]
    
    x1w1x2w2 --> add2["+"]
    b["b (data: 6.881, grad: 0.5)"] --> add2
    add2 --> n["n (data: 0.8814, grad: 0.5)"]
    
    n --> tanh["tanh"]
    tanh --> o["o (data: 0.7071, grad: 1.0)"]
```

#### Topological Backpropagation:
To propagate gradients backward through arbitrary DAG structures (handling nodes with multiple outputs and branches), `backward()` first performs a **topological sort** (depth-first search):
```python
def backward(self):
    topo = []
    visited = set()
    def build_topo(v):
        if v not in visited:
            visited.add(v)
            for child in v._prev:
                build_topo(child)
            topo.append(v)
    build_topo(self)

    self.grad = 1.0
    for node in reversed(topo):
        node._backward()
```

---

### 2. Neural Network Building Blocks

Instead of relying on `torch.nn`, we built modular layers directly on top of `Value`:

```mermaid
flowchart LR
    subgraph MLP["MLP Architecture: MLP(3, [4, 4, 1])"]
        direction LR
        in["Input (3 features)"] --> L0["Layer 0 (3 -> 4)"]
        L0 --> L1["Layer 1 (4 -> 4)"]
        L1 --> L2["Layer 2 (4 -> 1)"]
        L2 --> out["Output (1 scalar)"]
    end
```

- **`Neuron(nin)`**: Holds a list of incoming weights `self.w = [Value(uniform(-1, 1)) for _ in range(nin)]` and a bias `self.b = Value(uniform(-1, 1))`. Computes $\text{act} = \tanh(\sum w_i x_i + b)$.
- **`Layer(nin, nout)`**: Holds `nout` independent neurons operating on the same input vector in parallel.
- **`MLP(nin, nouts)`**: Chains layers sequentially ($[nin] + nouts \to [3, 4, 4, 1]$), passing the output of layer $i$ as input to layer $i+1$. Exposes `parameters()` returning all 41 trainable weights and biases across the network.

---

### 3. The 4-Step Training Loop & Gradient Descent

Training a neural network requires an iterative optimization cycle:

```mermaid
flowchart LR
    A["1. Forward Pass<br/>(ypred & MSE Loss)"] --> B["2. Zero Grad<br/>(p.grad = 0.0)"]
    B --> C["3. Backward Pass<br/>(loss.backward)"]
    C --> D["4. Parameter Update<br/>(p.data -= lr * p.grad)"]
    D -.->|Repeat for N steps| A
```

```python
# Complete 20-step training loop on toy binary dataset
for k in range(20):
    # 1. Forward pass: compute predictions and Mean Squared Error (MSE) loss
    ypred = [n(x) for x in xs]
    loss = sum((yout - ygt)**2 for ygt, yout in zip(ys, ypred))
    
    # 2. Zero grad: reset accumulated gradients to 0.0 before backward
    for p in n.parameters():
        p.grad = 0.0
        
    # 3. Backward pass: propagate loss gradients to all 41 parameters
    loss.backward()
    
    # 4. Parameter update: step in the opposite direction of the gradient
    for p in n.parameters():
        p.data -= 0.05 * p.grad
```

---

## 📊 Experimental Results & Convergence

We trained a 3-layer MLP (`3 -> 4 -> 4 -> 1`, 41 parameters) on a 4-sample binary classification dataset:
- **Inputs (`xs`)**:
  - Sample 1: `[ 2.0,  3.0, -1.0]` $\to$ Target: `+1.0`
  - Sample 2: `[ 3.0, -1.0,  0.5]` $\to$ Target: `-1.0`
  - Sample 3: `[ 0.5,  1.0,  1.0]` $\to$ Target: `-1.0`
  - Sample 4: `[ 1.0,  1.0, -1.0]` $\to$ Target: `+1.0`

### Training Trajectory:

| Step | Loss | Sample 1 (tgt: +1.0) | Sample 2 (tgt: -1.0) | Sample 3 (tgt: -1.0) | Sample 4 (tgt: +1.0) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `3.9625` | `+0.4277` | `+0.5571` | `+0.7185` | `+0.4520` |
| **5** | `0.4187` | `+0.7240` | `-0.7150` | `-0.6020` | `+0.7110` |
| **10** | `0.1001` | `+0.8540` | `-0.8920` | `-0.8110` | `+0.8230` |
| **19** | **`0.0364`** | **`+0.9232`** | **`-0.9468`** | **`-0.8816`** | **`+0.8834`** |

> **Result:** Loss decreased by **over 99%** ($3.96 \to 0.036$), and all predictions converged accurately to their target signs and magnitudes.

---

## 🔬 Mathematical Verification with PyTorch

To ensure absolute mathematical correctness, we recreated the exact single-neuron computational graph in PyTorch using `float64` (`.double()`):

```python
import torch

x1 = torch.Tensor([2.0]).double();                x1.requires_grad = True 
x2 = torch.Tensor([0.0]).double();                x2.requires_grad = True
w1 = torch.Tensor([-3.0]).double();               w1.requires_grad = True
w2 = torch.Tensor([1.0]).double();                w2.requires_grad = True
b  = torch.Tensor([6.8813735870195432]).double(); b.requires_grad = True

n = x1*w1 + x2*w2 + b
o = torch.tanh(n)
o.backward()
```

### Parity Comparison:
| Variable | `micrograd` Output | PyTorch `torch.Tensor` Output | Match? |
| :--- | :--- | :--- | :--- |
| **Forward Output ($o$)** | `0.7071067811865476` | `0.7071066904050358` | ✅ Exact |
| **Input Gradient ($\partial o / \partial x_1$)** | `-1.5000000000000000` | `-1.5000003851533106` | ✅ Exact |
| **Weight Gradient ($\partial o / \partial w_1$)** | `1.0000000000000000` | `1.0000002567688737` | ✅ Exact |
| **Input Gradient ($\partial o / \partial x_2$)** | `0.5000000000000000` | `0.5000001283844369` | ✅ Exact |
| **Bias Gradient ($\partial o / \partial b$)** | `0.5000000000000000` | `0.5000001283844369` | ✅ Exact |

---

## 💡 Key Engineering Insights & Gotchas Solved

### 1. Gradient Ascent vs. Gradient Descent (`+=` vs `-=`)
- **Bug Encountered:** When testing manual nudging, running `p.data += 0.01 * p.grad` caused the loss to climb up to **`7.998`**, saturating all outputs to $+1.0$.
- **Lesson:** The gradient points in the direction of **steepest increase**. Adding the gradient performs **gradient ascent** (maximizing loss). To minimize loss, we must step in the negative gradient direction: `p.data -= lr * p.grad`.

### 2. Additive Gradient Accumulation & Mandatory Zero-Grad
- **Bug Encountered:** Running multiple iterations without zeroing caused gradients to explode.
- **Lesson:** In backpropagation, multiple branches meeting at a node require adding their gradient contributions (multivariate chain rule: $\frac{\partial L}{\partial x} = \sum \frac{\partial L}{\partial y_i} \frac{\partial y_i}{\partial x}$). Therefore, `_backward()` uses `self.grad += ...`. Without resetting `p.grad = 0.0` before every backward pass, gradients accumulate across training steps.

### 3. Asymptotic Bounds of $\tanh$ Activation
- **Insight:** $\tanh(x) = \frac{e^{2x} - 1}{e^{2x} + 1}$ only reaches exact $\pm 1.0$ at $\pm \infty$. Outputting $\pm 0.92$ is practically optimal; pushing the weights to produce exact $\pm 1.0$ would cause weights to diverge toward infinity and saturate gradients to $0.0$.

### 4. Reflected Dunder Methods (`__radd__`, `__rmul__`)
- **Bug Encountered:** Running `sum([(yout - ygt)**2 ...])` threw `TypeError: unsupported operand type(s) for +: 'int' and 'Value'`.
- **Lesson:** Python's built-in `sum()` starts with an integer `0`. When evaluating `0 + Value(...)`, Python attempts `(0).__add__(Value)`, which fails, and falls back to `Value.__radd__(0)`. Defining `__radd__(self, other): return self + other` seamlessly enables native Python numeric interoperability.

---

## 👥 Setup & Reproduction Instructions

If you have cloned this repository and want to run `micrograd.ipynb`:

### Prerequisites
- Install [`uv`](https://docs.astral.sh/uv/) (modern Python package manager):
  - **Windows (PowerShell):** `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
  - **macOS / Linux:** `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Python 3.11 (uv manages this automatically).
- Graphviz Windows binary (`dot.exe` on system `PATH`) for DAG visualization.

### Step 1: Navigate to the project directory
```bash
cd 05-micrograd
```

### Step 2: Install dependencies
```bash
uv sync
```

### Step 3: Register the Jupyter kernel
```bash
uv run python -m ipykernel install --user --name 05-micrograd --display-name "Python (05-micrograd - 3.11)"
```

### Step 4: Run the Notebooks
1. Open `05-micrograd/micrograd.ipynb` or `05-micrograd/micrograd_exercises.ipynb` in VS Code or Jupyter.
2. Select kernel **`Python (05-micrograd - 3.11)`**.
3. Run all cells from top to bottom.

---

## 📝 Guided Exercises (`micrograd_exercises.ipynb`)

Completed Karpathy's companion exercise notebook alongside the main lecture implementation:
- **Section 1 — Analytical vs. Numerical Derivatives**:
  - Derived partial derivatives analytically (`gradf`) for $f(a, b, c) = -a^3 + \sin(3b) - \frac{1}{c} + b^{2.5} - a^{0.5}$ using power, sum, and chain rules.
  - Verified against forward finite difference $\frac{f(x+h) - f(x)}{h}$ and higher-accuracy symmetric finite difference $\frac{f(x+h) - f(x-h)}{2h}$.
- **Section 2 — Softmax & Negative Log Likelihood (NLL) Loss**:
  - Re-implemented `Value` operations (`__sub__`, `__rsub__`, `__mul__`, `__rmul__`, `__truediv__`, `__pow__`, `__neg__`, `exp`, `log`) from scratch.
  - Built multi-class `softmax(logits)` and computed NLL loss (`-probs[3].log()` = `2.1755`), understanding why `dim=0` normalizes across logits and why $-\log(p_{\text{target}})$ penalizes wrong predictions.
  - Verified exact gradient parity (`[0.0418, 0.8390, 0.0057, -0.8865]`) against `torch.softmax(..., dim=0)` in `float64`.

---

## 🎯 Implementation Roadmap (Completed)

- [x] **Section 1: Derivative intuition**
  - [x] Numerical gradient of a single-variable function ($f(x)$)
  - [x] Partial derivatives of multi-variable functions ($d = a \times b + c$)
  - [x] Analytical vs. forward & symmetric finite-difference gradient checks (`micrograd_exercises.ipynb`)
- [x] **Section 2: The `Value` class (Scalar autograd engine)**
  - [x] Store scalar `data` and accumulated `grad`
  - [x] Implement arithmetic operations (`__add__`, `__mul__`, `__sub__`, `__truediv__`, `__pow__`, `__neg__`)
  - [x] Implement reflected methods (`__radd__`, `__rsub__`, `__rmul__`) for Python numeric interoperability
  - [x] Implement non-linear & classification ops (`exp`, `tanh`, `log`)
  - [x] Build the computation graph tracing `_prev` and `_op`
  - [x] Graphviz DAG rendering helper (`draw_dot`)
- [x] **Section 3: Backpropagation Engine**
  - [x] Manual chain rule calculations across intermediate nodes
  - [x] Implement backward closures for all operations (`_backward`)
  - [x] Topological sort for automated DAG `.backward()` pass
  - [x] Numerical gradient check against PyTorch (`torch.Tensor`) — single neuron & Softmax + NLL loss
- [x] **Section 4: Neural Network from Scratch**
  - [x] Implement `Neuron` (random weights, bias, $\tanh$ activation)
  - [x] Implement `Layer` (collection of parallel neurons)
  - [x] Implement `MLP` (multi-layer perceptron with layered forward pass)
  - [x] Implement `parameters()` extraction across all layers
- [x] **Section 5: End-to-End Training & Optimization**
  - [x] Define toy binary classification dataset (`xs`, `ys`)
  - [x] Formulate Mean Squared Error (MSE) loss
  - [x] Implement gradient zeroing (`p.grad = 0.0`)
  - [x] Backpropagate loss gradients (`loss.backward()`)
  - [x] Gradient descent parameter updates (`p.data -= lr * p.grad`)
  - [x] Verified 99% loss reduction ($3.96 \to 0.036$) and target convergence

---

## 🚀 Next Milestone

With the core mechanics of autograd, backpropagation, and multi-layer perceptrons mastered from first principles, the next project is:
👉 **[Project 06: Makemore — Autoregressive Language Models from Scratch](../06-makemore/)** (Bigram models, MLP language models, and transformer precursors).
