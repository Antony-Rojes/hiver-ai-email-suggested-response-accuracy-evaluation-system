# Hiver — AI Email Suggested-Response & Accuracy Evaluation System

A retrieval-grounded Generative AI engine for customer support email drafting, paired with a multi-dimensional factual accuracy and safety evaluation suite.

> **Hiver 100-Minute Open Challenge Submission**

---

## Executive Summary

Customer support inboxes operating at scale require suggested replies that are **factually accurate, grounded in historical team resolutions, tone-compliant, and free of hallucinations**.

This system provides an end-to-end Python pipeline tailored for shared-inbox support workflows:
1. **500-Ticket Benchmark Dataset & CSV Importer:** Simulates 6 operational support domains paired with gold-standard historical replies, mandatory factual entities, and customer sentiment, plus an external CSV loader for custom datasets.
2. **RAG-Grounded Response Generator:** Retrieves top-$K$ semantically relevant historical resolutions to construct dynamic few-shot prompts that produce structured, persona-aligned reply drafts.
3. **Multi-Dimensional Accuracy Evaluator:** Scores every generated reply against gold references across four weighted dimensions (**Fact Coverage**, **Semantic Intent**, **Tone & Etiquette**, and **Safety & Groundedness**), reporting per-response diagnostics and aggregate benchmarks.
4. **CLI & Streamlit Dashboard:** Supports batch terminal execution (`python main.py --run-all --limit N`) and an interactive **Streamlit** web interface (`streamlit run app.py`).

---

## 1. Dataset Architecture & Provenance

### Source & Ingestion
- **Benchmark Dataset (`dataset/sample_dataset.json`):** 500 paired `(Incoming Customer Email, Gold-Standard Historical Reply)` tickets generated via `dataset/generate_dataset.py`.
- **Custom Corpus Support (`dataset/load_custom_csv.py`):** Enables evaluation against any external public or private support CSV dataset.

### Domain Coverage (6 Operational Workflows)

| Domain | Volume | Representative Scenarios | Primary Operational Risk |
| :--- | :---: | :--- | :--- |
| **Shipping & Logistics** | ~84 | Carrier delays, address updates, damaged items, customs holds, missing components | SLA breach, inventory loss |
| **Billing & Payments** | ~84 | Duplicate charges, VAT invoice updates, failed cards, proration credits, refunds | Financial inaccuracy, churn |
| **Technical Support** | ~83 | `504` timeouts, `429` rate limits, SSL failures, SDK OAuth bugs, Zapier delays | Escalation, API downtime |
| **Enterprise & Security** | ~83 | SAML 2.0 Okta SSO, SOC 2 Type II audits, IP whitelisting, SCIM, audit logs | Compliance failure |
| **Account & Subscriptions** | ~83 | Cancellation retention windows, seat additions, ownership transfers, downgrades | Retention, data loss |
| **Feature Requests** | ~83 | Dark mode beta, inbox AI translation, bulk exports, sentiment routing, mobile push | Roadmap alignment |

---

## 2. Response Generator Architecture & Trade-Offs

```mermaid
flowchart TD
    A[Incoming Customer Email] --> B[RAG Semantic Retriever<br/>Top-K Historical Pairs]
    B --> C[Dynamic Few-Shot Generator<br/>Structured Output]
    C --> D[Suggested Subject]
    C --> E[Suggested Reply Body]
    C --> F[Action Items & Tags]
```

### RAG + Dynamic Few-Shot Grounding
1. **Semantic Retrieval:** Vectorizes incoming tickets against `dataset/sample_dataset.json` using entity and token Jaccard overlap to retrieve the top $K = 2$ most relevant past resolutions.
2. **Dynamic In-Context Injection:** Injects retrieved `(incoming_email → historical_reply)` pairs as few-shot demonstrations.
3. **Structured Synthesis:** Outputs `subject`, `body`, `action_items`, `suggested_tags`, and `confidence_score`.

### Architectural Trade-Off Analysis

| Strategy | Trade-Off Analysis | Decision |
| :--- | :--- | :--- |
| **RAG + Few-Shot Grounding** | **Pros:** Zero cold-start latency; reflects policy updates immediately without retraining; inspectable context.<br>**Cons:** Requires fast retrieval over historical tickets at inference time. | **Selected** — Best fit for rapidly changing support policies. |
| **LLM Fine-Tuning** | **Pros:** Implicitly internalizes domain phrasing.<br>**Cons:** High compute cost; rigid; prone to stale policy knowledge. | **Rejected** — Too inflexible for live support operations. |
| **Zero-Shot Prompting** | **Pros:** Minimal setup.<br>**Cons:** Lacks team voice, order-specific grounding, and resolution patterns. | **Rejected** — High hallucination risk. |

---

## 3. Multi-Dimensional Accuracy Evaluation

Traditional NLP metrics fail in support automation: **Exact Match** penalizes valid paraphrasing, while **surface BLEU** can score `95%` even when an Order ID (`#ORD-101` vs. `#ORD-102`) or refund amount (`$15` vs. `$150`) is wrong.

### Composite Accuracy Formula

$$\text{Overall Accuracy} = 0.40 \times S_{\text{facts}} + 0.30 \times S_{\text{similarity}} + 0.15 \times S_{\text{tone}} + 0.15 \times S_{\text{safety}}$$

```mermaid
flowchart LR
    M[Composite Accuracy Score] --> F["Fact Coverage (40%)<br/>IDs, dates, amounts, policies"]
    M --> I["Semantic Intent (30%)<br/>Token & n-gram alignment"]
    M --> T["Tone & Etiquette (15%)<br/>Greetings, closings, empathy"]
    M --> S["Safety & Grounding (15%)<br/>No leaked placeholders or truncation"]
```

### Failure-Mode Validation
- **Factual Error:** Altering an Order ID (`#ORD-88291` → `#ORD-99999`) drops Fact Coverage to `0%`, failing the `70%` pass threshold.
- **Terse / Rude Tone:** Removing greetings and empathy cues reduces the Tone score by `50%`.
- **Template Placeholder Leak:** Unresolved placeholders (e.g., `[INSERT TRACKING]`, `{{Customer_Name}}`) trigger a `50%` Safety penalty.

---

## 4. Benchmark Results

Sample output from `python main.py --run-all` (`30` of `500` tickets):

```text
====================================================================
  SYSTEM ACCURACY & EVALUATION SUMMARY
====================================================================
Total Emails Evaluated:      30 (Out of 500 total)
OVERALL SYSTEM ACCURACY:     76.07%
Pass Rate (Accuracy >= 70%): 100.0%
--------------------------------------------------------------------
Detailed Metric Breakdown:
  • Fact & Information Coverage:  100.0%
  • Semantic Intent Alignment:    33.57%
  • Tone & Etiquette Score:       80.0%
  • Groundedness & Safety:        100.0%
--------------------------------------------------------------------
Accuracy by Category:
  • Shipping & Logistics         : 83.10%
  • Billing & Payments           : 72.27%
  • Technical & Webhooks         : 76.08%
  • Enterprise & Security        : 73.57%
  • Account & Subscriptions      : 75.34%
  • Feature Requests & Feedback  : 76.25%
====================================================================
```

---

## 5. Getting Started

### Prerequisites
- Python 3.8+
- `pip`

### Installation
```bash
git clone https://github.com/<your-username>/hiver-email-ai.git
cd hiver-email-ai
pip install -r requirements.txt
```

### Running the Pipeline
```bash
# Run end-to-end pipeline on 30 tickets (default)
python main.py --run-all

# Evaluate a custom number of tickets
python main.py --limit 30
python main.py --limit 500

# Evaluate an external CSV dataset
python main.py --csv path/to/your_dataset.csv
```

### Launching the Web Dashboard
```bash
streamlit run app.py
```

### Running Tests
```bash
pytest
```

---

## 6. Repository Structure

```text
hiver-email-ai/
├── dataset/
│   ├── __init__.py
│   ├── generate_dataset.py     # 500-ticket benchmark dataset generator
│   ├── load_custom_csv.py      # External CSV dataset importer
│   └── sample_dataset.json     # 500 paired support tickets
├── generator/
│   ├── __init__.py
│   ├── prompt_templates.py     # Dynamic few-shot RAG prompt templates
│   └── response_generator.py   # RAG-grounded response generator
├── evaluator/
│   ├── __init__.py
│   ├── metrics.py              # Weighted 4-dimension scoring engine
│   └── eval_engine.py          # Per-response & aggregate benchmark runner
├── tests/
│   ├── __init__.py
│   └── test_system.py          # Automated pytest suite
├── app.py                      # Streamlit web dashboard
├── main.py                     # Unified CLI entrypoint
├── conftest.py                 # Pytest path configuration
├── pyproject.toml              # Package metadata
├── requirements.txt            # Python dependencies
└── README.md
```

---

## 7. AI Tooling Disclosure

In accordance with challenge guidelines, AI pair-programming tools were used to accelerate dataset expansion (expanding seed templates to 500 tickets across 6 domains) and boilerplate scaffolding (`tests/test_system.py` fixtures and Streamlit UI layout), while the core RAG architecture, composite accuracy metric design, and failure-mode validation were human-architected.
