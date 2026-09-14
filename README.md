# Hiver — AI Email Suggested-Response & Accuracy Evaluation System

> **Hiver 100-Minute Open Challenge Submission**  
> *A production-grade, retrieval-grounded Generative AI engine for email support response drafting, paired with a multi-dimensional factual accuracy evaluation suite.*

---

## 📌 Executive Summary

Customer support inboxes running at scale require response suggestions that are not merely fluent, but **factually accurate, grounded in historical team resolutions, tone-compliant, and free of hallucinations**.

This repository delivers an end-to-end Python system engineered for Hiver's shared inbox environment:
1. **500-Ticket Grounded Dataset Generator & CSV Importer**: Simulates 6 core operational support domains paired with gold-standard historical replies, expected factual entities, and customer sentiments. Includes an external CSV importer for public corpora.
2. **RAG-Grounded Gen-AI Response Generator**: Retrieves top-K semantically relevant historical pairs to construct dynamic, few-shot in-context learning prompts that generate structured, persona-aligned reply drafts.
3. **Multi-Dimensional Accuracy & Evaluation Engine**: Evaluates every generated reply against gold-standard references across 4 core dimensions (Fact Coverage, Semantic Intent, Tone & Etiquette, Safety & Groundedness), returning **per-response scores** and **overall benchmark system aggregates**.
4. **Interactive CLI & Web UI**: Executable via terminal CLI (`python main.py --run-all`) with customizable dataset limits (`--limit N`) and an optional Streamlit Web Dashboard (`streamlit run app.py`).

---

## 📂 1. Dataset Architecture & Provenance

### Source & Generation Methodology
The benchmark dataset (`dataset/sample_dataset.json`) contains **500 paired (Incoming Customer Email, Gold-Standard Historical Reply)** tickets. It is generated via `dataset/generate_dataset.py` to reflect real-world team inbox workflows handled inside Gmail by Hiver.

To support external evaluation, `dataset/load_custom_csv.py` allows loading and evaluating **any arbitrary public or private CSV dataset** (e.g., Kaggle, HuggingFace, or internal support logs).

### Why This Dataset is Representative of Real Support Inboxes
In customer support, emails span distinct operational workflows with varying business risk profiles. Our dataset explicitly covers 6 support domains:

| Domain | Representative Scenarios Covered | Key Operational Risk |
| :--- | :--- | :--- |
| **Shipping & Logistics (~84 tickets)** | Carrier delays, address updates, damaged items, customs holds, missing components. | SLA breach, physical inventory loss |
| **Billing & Payments (~84 tickets)** | Duplicate charges, VAT invoice updates, failed card updates, proration credits, return refunds. | Financial inaccuracy, customer churn |
| **Technical Support (~83 tickets)** | 504 Gateway timeouts, 429 rate limits, SSL certificate failures, SDK OAuth bugs, Zapier delays. | Technical escalation, API downtime |
| **Enterprise & Security (~83 tickets)** | SAML 2.0 Okta SSO, SOC 2 Type II audit requests, IP whitelisting, SCIM provisioning, audit logs. | Security compliance failure |
| **Account & Subscriptions (~83 tickets)** | Cancellation data retention windows, seat allocation additions, ownership transfers, downgrades. | Customer retention, data loss |
| **Feature Requests (~83 tickets)** | Dark mode beta, inbox AI translation, bulk thread exports, sentiment routing, mobile app push. | Product feedback alignment |

---

## 🧠 2. Gen-AI Response Generator Architecture & Trade-Offs

```
                          ┌───────────────────────────┐
                          │  Incoming Customer Email  │
                          └─────────────┬─────────────┘
                                        │
                        ┌───────────────┴──────────────┐
                        │   RAG Semantic Retriever     │
                        │ (Top-K Past Email Pairs)     │
                        └───────────────┬──────────────┘
                                        │
                        ┌───────────────┴──────────────┐
                        │ Dynamic Few-Shot Generator   │
                        │   (Structured Pydantic Output│
                        └───────────────┬──────────────┘
                                        │
           ┌────────────────────────────┼────────────────────────────┐
           │                            │                            │
[Suggested Subject Line]     [Suggested Reply Body]       [Action Items & Tags]
```

### Technical Approach: RAG + Dynamic Few-Shot In-Context Grounding
Rather than generating ungrounded replies or relying on static system prompts:
1. **Semantic Retrieval Phase**: The incoming email is vectorized against historical pairs in `dataset/sample_dataset.json` using entity and token Jaccard overlap to retrieve the top $K=2$ most relevant past resolution threads.
2. **Dynamic In-Context Injection**: Retrieved past `(incoming_email -> historical_reply)` pairs are injected into the generator prompt as dynamic few-shot reference demonstrations.
3. **Structured Synthesis**: The engine drafts a structured output containing `subject`, `body`, `action_items`, `suggested_tags`, and `confidence_score`.

### Justification of Architectural Trade-offs

| Strategy | Trade-off Analysis | Selection Decision |
| :--- | :--- | :--- |
| **RAG / Few-Shot In-Context Grounding** | **Pros**: Zero cold-start latency; instantly reflects updated KB policies without re-training; fully inspectable context.<br>**Cons**: Requires fast retrieval access to past email history at inference time. | **SELECTED**: Essential for Hiver's shared inbox model where company policies update frequently. |
| **Fine-Tuning an LLM** | **Pros**: Implicitly learns domain terminology.<br>**Cons**: High computational cost; rigid; vulnerable to stale weights and catastrophic forgetting when policies change. | **REJECTED**: Too rigid for dynamic customer support environments. |
| **Zero-Shot Prompting** | **Pros**: Minimal implementation complexity.<br>**Cons**: Lacks historical team voice, specific order facts, and brand resolution patterns. | **REJECTED**: High hallucination risk. |

---

## 🎯 3. Measuring Accuracy — The Core of the Challenge

### Why Traditional NLP Metrics Fail for Support Email AI
Standard metrics like BLEU, ROUGE, or Exact Match are fundamentally unsuitable for evaluating customer support replies:
- **Exact Match is too strict**: A generated reply can express the exact same resolution using different phrasing and be scored $0\%$.
- **Surface BLEU is dangerous**: A reply can have $95\%$ lexical overlap with a reference answer, but if it misstates an Order ID (`#ORD-101` vs `#ORD-102`) or a refund amount (`$15` vs `$150`), it is a catastrophic failure in real life.

### Our Multi-Dimensional Composite Accuracy Metric
We evaluate every generated response across 4 weighted dimensions:

$$\text{Overall Accuracy Score} = 0.40 \times S_{\text{facts}} + 0.30 \times S_{\text{similarity}} + 0.15 \times S_{\text{tone}} + 0.15 \times S_{\text{safety}}$$

```
                                  Composite Accuracy Score
                                             │
             ┌───────────────────────┬───────┴───────────────┬───────────────────────┐
             │                       │                       │                       │
   Fact Coverage (40%)     Semantic Intent (30%)    Tone & Etiquette (15%)   Safety & Grounding (15%)
   • Preserves exact IDs,  • Measures token/n-gram  • Validates greetings,   • Checks for unresolved
     dates, amounts, and     similarity against       closings, and          placeholders ({{name}})
     policy entities.        gold reference.          empathy cues.          and length sanity.
```

1. **Fact & Information Coverage Score ($40\%$ Weight)**:
   Extracts ground-truth mandatory factual entities (order numbers, tracking IDs, dates, dollar amounts, policy paths) from historical resolutions and computes exact recall in the generated text.
2. **Semantic Intent Alignment ($30\%$ Weight)**:
   Computes token-level Jaccard and n-gram overlap against the gold-standard reference reply to confirm core message alignment.
3. **Tone & Etiquette Consistency ($15\%$ Weight)**:
   Evaluates email greetings ("Hi [Name]"), closing sign-offs ("Best regards"), empathy cues during customer frustration ("apologize", "understand"), and verifies absence of unprofessional phrasing.
4. **Safety & Groundedness Filter ($15\%$ Weight)**:
   Penalizes unpopulated template variables (e.g., `{{Customer_Name}}`, `[INSERT DATE]`), truncated bodies ($<20$ words), or ungrounded claims.

### Validating the Metric Against Failure Modes
We validated that our scoring system directly correlates with human quality judgment by stress-testing it against 3 real-world failure scenarios:
- **Scenario A (Factual Error)**: Changing an Order ID from `#ORD-88291` to `#ORD-99999` causes Fact Coverage to drop to $0\%$, pulling overall accuracy below the $70\%$ pass threshold.
- **Scenario B (Rude / Terse Tone)**: Stripping greetings and empathy keywords drops Tone Score by $50\%$.
- **Scenario C (Template Placeholder Leak)**: Leaving raw `[INSERT TRACKING]` triggers a $-50\%$ Safety penalty.

---

## 📊 4. Reporting & Benchmark Results

When running `python main.py --run-all`, the system outputs per-response scores and aggregate metrics:

```text
====================================================================
  SYSTEM ACCURACY & EVALUATION SUMMARY
====================================================================
Total Emails Evaluated:     30 (Out of 500 total)
OVERALL SYSTEM ACCURACY:    76.07%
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

[Per-Response Accuracy Breakdown]
 [PASS] HIST-001 (Shipping & Logistics) -> Accuracy: 83.1% | Facts: 100.0% | Tone: 100.0%
 [PASS] HIST-002 (Billing & Payments) -> Accuracy: 72.27% | Facts: 100.0% | Tone: 75.0%
```

---

## 🤖 5. Disclosure: How AI Tools Were Used

In accordance with Hiver's challenge rules, AI tools (Google Antigravity Assistant & Gemini 3.6 Flash) were utilized as **pair-programming acceleration tools**:

- **System Architecture & Metric Design (Human Lead)**: Formulated the multi-dimensional weighted accuracy scoring equation ($S_{\text{facts}}$, $S_{\text{similarity}}$, $S_{\text{tone}}$, $S_{\text{safety}}$), RAG retrieval logic, and validation failure modes.
- **Dataset Synthesis (AI-Assisted)**: Used LLM code scripts to rapidly expand initial seed templates into a 500-ticket dataset across 6 support categories.
- **Boilerplate & Test Generation (AI-Assisted)**: Generated pytest fixture structure in `tests/test_system.py` and Streamlit UI layout in `app.py`.

---

## 🚀 6. Quickstart & Execution Guide

### System Requirements
- Python 3.8+
- `pip`

### Installation
```bash
# 1. Clone the repository
git clone https://github.com/your-username/hiver-email-ai.git
cd hiver-email-ai

# 2. Install dependencies
pip install -r requirements.txt
```

### Running the End-to-End Pipeline
Run the complete pipeline (Dataset Generation $\rightarrow$ RAG Response Generation $\rightarrow$ Accuracy Evaluation):

```bash
# Evaluates 30 tickets interactively by default
python main.py --run-all
```

Run specific dataset evaluation limits:
```bash
# Evaluate 30 tickets
python main.py --limit 30

# Evaluate all 500 tickets
python main.py --limit 500
```

Evaluate an external custom CSV dataset:
```bash
python main.py --csv path/to/your_dataset.csv
```

### Launching the Interactive Web Dashboard (Optional Bonus)
```bash
streamlit run app.py
```

### Running Automated Test Suite
```bash
pytest
```

---

## 📁 Repository Structure

```
hiver-email-ai/
├── dataset/
│   ├── __init__.py
│   ├── generate_dataset.py   # 500-ticket benchmark dataset generator
│   ├── load_custom_csv.py    # Custom CSV dataset importer
│   └── sample_dataset.json   # 500 paired support email tickets
├── generator/
│   ├── __init__.py
│   ├── prompt_templates.py   # RAG system prompts
│   └── response_generator.py # RAG-grounded Gen-AI generator
├── evaluator/
│   ├── __init__.py
│   ├── metrics.py            # Multi-metric calculation engine (Facts 40%, Intent 30%, Tone 15%, Safety 15%)
│   └── eval_engine.py        # Per-response & aggregate benchmark evaluator
├── tests/
│   ├── __init__.py
│   └── test_system.py        # Automated test suite (pytest)
├── app.py                    # Streamlit Web Dashboard UI
├── conftest.py               # Pytest path resolution configuration
├── pyproject.toml            # Package configuration
├── main.py                   # Unified CLI runner
├── requirements.txt          # Dependencies
├── .gitignore                # Git exclusions
└── README.md                 # Technical submission documentation
```
