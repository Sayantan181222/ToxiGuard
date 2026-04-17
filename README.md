# 🛡️ ToxiGuard — Toxic Content Filter & Cyberbullying Detector

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-1.50+-red?logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/HuggingFace-Transformers-yellow?logo=huggingface&logoColor=white" />
  <img src="https://img.shields.io/badge/Model-toxic--bert-green" />
  <img src="https://img.shields.io/badge/License-MIT-lightgrey" />
</p>

**ToxiGuard** is a real-time, NLP-powered content moderation tool that detects toxic language, cyberbullying, insults, threats, and hate speech in user-submitted text. It runs entirely in the browser as a Streamlit web application with a premium dark-themed UI.

> **No training required.** The app uses a pre-trained Transformer model from Hugging Face, so you can run it out of the box with zero machine learning expertise.

---

## 📸 Features

| Feature | Description |
|---|---|
| 🧠 **Real-Time Detection** | Instantly classifies any text as *Toxic* or *Safe* using a BERT-based NLP model |
| 📊 **Visual Toxicity Gauge** | An animated bar that fills green → yellow → red based on the toxicity confidence score |
| 🔇 **Auto Text Censoring** | Toxic content is shown in a censored format with offensive words replaced by `****` |
| ⚡ **Quick Test Examples** | Sidebar buttons let you test with pre-written Friendly, Insult, Threat, and Cyberbully texts |
| 🕒 **Session History** | Tracks all your analyses during the session with Safe/Toxic badges |
| 📈 **Live Stats Dashboard** | Real-time counters in the sidebar showing Total / Safe / Toxic scan counts |
| 🎨 **Premium Dark UI** | Fully custom CSS with gradients, animations, card layouts, and Google Fonts |

---

## 🏗️ Project Structure

```
Natural_Language_Processing/
├── app.py              # Main Streamlit application (UI + NLP logic)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.9+**
- **pip** (Python package manager)
- An active **internet connection** (required only on the first run to download the model from Hugging Face — ~440 MB)

### Installation

```bash
# 1. Clone or navigate to the project directory
cd Natural_Language_Processing

# 2. Install dependencies
pip3 install -r requirements.txt

# 3. Run the application
python3 -m streamlit run app.py
```

The app will open in your browser at **http://localhost:8501**.

> **Note:** On the very first run, the app will download the `unitary/toxic-bert` model from Hugging Face. This may take 30–60 seconds depending on your internet speed. Subsequent runs load the model from cache and are near-instant.

---

## 🧠 How the Model Works Internally

This section explains the complete NLP pipeline that powers ToxiGuard, from raw text input to the final toxicity prediction.

### The Model: `unitary/toxic-bert`

ToxiGuard uses the **`unitary/toxic-bert`** model, a fine-tuned version of Google's **BERT (Bidirectional Encoder Representations from Transformers)**. Here's a deep dive into what happens when you click "Analyse Content":

---

### Step 1 — Tokenisation

Raw text cannot be fed directly into a neural network. The first step is **tokenisation**, which converts human-readable text into numerical tokens the model can understand.

```
Input:  "You are a terrible person"

Tokenised: [101, 2017, 2024, 1037, 6659, 2711, 102]
             [CLS]  you   are    a   terrible person [SEP]
```

- **`[CLS]`** (token 101) is a special token prepended to every input. The model's final prediction is based on the hidden state of this token.
- **`[SEP]`** (token 102) marks the end of the input sequence.
- BERT uses a **WordPiece** tokeniser, which can split unknown words into sub-word units:
  ```
  "cyberbullying" → ["cyber", "##bully", "##ing"]
  ```

The tokeniser also generates an **attention mask** (1 for real tokens, 0 for padding) and **token type IDs** (used in sentence-pair tasks).

---

### Step 2 — Embedding Layer

Each token ID is converted into a dense vector (a list of 768 numbers) through three types of embeddings that are **summed together**:

| Embedding Type | Purpose |
|---|---|
| **Token Embedding** | Captures the semantic meaning of each word/sub-word |
| **Position Embedding** | Encodes the position of each token in the sentence (1st word, 2nd word, etc.) |
| **Segment Embedding** | Distinguishes between sentence A and sentence B (used in pair tasks) |

```
"terrible" → Token Embed [0.12, -0.34, 0.56, ...] (768 dims)
           + Position Embed [0.01, 0.02, -0.01, ...]
           + Segment Embed [0.00, 0.01, 0.00, ...]
           = Final Embedding [0.13, -0.31, 0.55, ...]
```

---

### Step 3 — 12 Transformer Encoder Layers (Self-Attention)

This is the **core of BERT** and where the "magic" happens. The embedding vectors pass through **12 stacked Transformer encoder layers**. Each layer has two sub-components:

#### a) Multi-Head Self-Attention

Self-attention allows each word to "look at" every other word in the sentence to understand context. For example:

```
"I love this, it's not terrible at all"
```

A simple keyword model would flag "terrible" as toxic. But self-attention lets the model see that "not" modifies "terrible", effectively reversing its meaning. The model learns **contextual relationships**.

The mechanism works as follows:
1. For each token, compute three vectors: **Query (Q)**, **Key (K)**, and **Value (V)**.
2. Calculate attention scores: `Attention = softmax(Q × Kᵀ / √d) × V`
3. This produces a weighted sum where each word "attends to" the most relevant other words.

BERT uses **12 attention heads** in parallel, each learning different types of relationships (e.g., one head might focus on syntax, another on sentiment).

#### b) Feed-Forward Network

After attention, each token's representation passes through a two-layer feed-forward network with a GELU activation function:

```
FFN(x) = GELU(x · W₁ + b₁) · W₂ + b₂
```

Each layer also uses **Layer Normalisation** and **Residual Connections** to stabilise training.

---

### Step 4 — Classification Head

After all 12 layers, the model extracts the hidden state of the **`[CLS]` token** — a 768-dimensional vector that now encodes a rich, contextual representation of the entire input sentence.

This vector is passed through a **classification head** (a simple linear layer):

```
logits = W · h_CLS + b
```

Where:
- `h_CLS` is the 768-dim hidden state of [CLS]
- `W` is a learned weight matrix (768 × 2)
- `b` is a bias vector
- Output: 2 raw scores (logits) — one for "toxic" and one for "non-toxic"

---

### Step 5 — Softmax & Prediction

The raw logits are passed through a **softmax function** to convert them into probabilities:

```
P(toxic)     = e^(logit_toxic) / (e^(logit_toxic) + e^(logit_nontoxic))
P(non-toxic) = e^(logit_nontoxic) / (e^(logit_toxic) + e^(logit_nontoxic))
```

Example output:
```
Input:  "You are a terrible person"
Output: { "label": "toxic", "score": 0.94 }
→ 94% confident this is toxic content
```

---

### Complete Pipeline Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                        USER INPUT TEXT                           │
│              "You are so stupid and useless"                     │
└──────────────────────┬───────────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│                   1. TOKENISATION (WordPiece)                    │
│  [CLS] you are so stupid and useless [SEP]                      │
│  → [101, 2017, 2024, 2061, 5765, 1998, 11809, 102]             │
└──────────────────────┬───────────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│              2. EMBEDDING LAYER (768 dimensions)                 │
│  Token Embeddings + Position Embeddings + Segment Embeddings     │
└──────────────────────┬───────────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│         3. TRANSFORMER ENCODER × 12 LAYERS                       │
│  ┌────────────────────────────────────────┐                      │
│  │  Multi-Head Self-Attention (12 heads)  │ ← Each word attends  │
│  │  + Layer Norm + Residual Connection    │   to every other word │
│  ├────────────────────────────────────────┤                      │
│  │  Feed-Forward Network (GELU)           │ ← Non-linear         │
│  │  + Layer Norm + Residual Connection    │   transformation     │
│  └────────────────────────────────────────┘                      │
│          (repeated 12 times)                                     │
└──────────────────────┬───────────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│           4. EXTRACT [CLS] TOKEN HIDDEN STATE                    │
│              h_CLS = [0.82, -0.15, 0.44, ...]  (768 dims)       │
└──────────────────────┬───────────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│           5. CLASSIFICATION HEAD (Linear Layer)                  │
│              logits = W × h_CLS + b → [3.2, -1.8]               │
└──────────────────────┬───────────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│           6. SOFTMAX → PROBABILITIES                             │
│              P(toxic) = 0.94   |   P(safe) = 0.06               │
│              VERDICT: ⛔ TOXIC (94% confidence)                  │
└──────────────────────────────────────────────────────────────────┘
```

---

### Training Background

The model was **not trained by us**. It was trained by [Unitary AI](https://www.unitary.ai/) using the following process:

1. **Pre-training (by Google):** BERT was first pre-trained on a massive corpus of English text (Wikipedia + BookCorpus — ~3.3 billion words) using two objectives:
   - **Masked Language Modelling (MLM):** Randomly mask 15% of tokens and train the model to predict them.
   - **Next Sentence Prediction (NSP):** Train the model to predict whether sentence B follows sentence A.

2. **Fine-tuning (by Unitary AI):** The pre-trained BERT was then fine-tuned on the [**Jigsaw Toxic Comment Classification Challenge**](https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge) dataset from Kaggle, which contains:
   - **~160,000** Wikipedia comments
   - Each labelled for: `toxic`, `severe_toxic`, `obscene`, `threat`, `insult`, `identity_hate`
   - The fine-tuning process adjusts BERT's weights to specialise in toxicity detection.

---

## 🛠️ Technologies Used

| Technology | Role |
|---|---|
| **Python 3.9+** | Core programming language |
| **Streamlit** | Web application framework for the interactive UI |
| **Hugging Face Transformers** | Library for loading and running the pre-trained NLP model |
| **PyTorch** | Deep learning backend used by Transformers for tensor operations |
| **unitary/toxic-bert** | Pre-trained BERT model fine-tuned for toxic content classification |

---

## 📚 Key NLP Concepts Demonstrated

| Concept | Description |
|---|---|
| **Text Classification** | Categorising input text into predefined classes (toxic vs. safe) |
| **Transfer Learning** | Using a model pre-trained on general text and fine-tuned for a specific task |
| **Tokenisation** | Converting raw text into numerical representations using WordPiece |
| **Self-Attention** | Allowing the model to weigh the importance of different words relative to each other |
| **Transformer Architecture** | The encoder-only architecture that powers BERT |
| **Inference** | Running a trained model on new, unseen data to make predictions |

---

## 📄 License

This project is for **educational and academic purposes**. The `unitary/toxic-bert` model is available under the Apache 2.0 licence on Hugging Face.

---

## 🙏 Acknowledgements

- [**Hugging Face**](https://huggingface.co/) for the Transformers library and model hosting
- [**Unitary AI**](https://www.unitary.ai/) for training and publishing the `toxic-bert` model
- [**Jigsaw / Google**](https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge) for the Toxic Comment Classification dataset
- [**Streamlit**](https://streamlit.io/) for the web application framework
- [**Google Research**](https://arxiv.org/abs/1810.04805) for the original BERT paper: *"BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding"*
