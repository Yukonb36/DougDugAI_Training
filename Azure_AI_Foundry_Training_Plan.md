# DougDug AI — Azure AI Foundry Training Plan

**Project:** DougDug — Autonomous Vehicle Price Negotiation Digital Twin  
**Platform:** Microsoft Azure AI Foundry  
**Version:** 1.0  
**Date:** March 2026  

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Model Selection & Rationale](#2-model-selection--rationale)
3. [Azure AI Foundry Project Setup](#3-azure-ai-foundry-project-setup)
4. [Data Preparation Strategy](#4-data-preparation-strategy)
5. [Retrieval-Augmented Generation (RAG) Setup](#5-retrieval-augmented-generation-rag-setup)
6. [Fine-Tuning Strategy](#6-fine-tuning-strategy)
7. [Prompt Engineering & System Prompt Architecture](#7-prompt-engineering--system-prompt-architecture)
8. [Orchestration with Prompt Flow](#8-orchestration-with-prompt-flow)
9. [Evaluation Framework](#9-evaluation-framework)
10. [Deployment Architecture](#10-deployment-architecture)
11. [Monitoring & Continuous Improvement](#11-monitoring--continuous-improvement)
12. [Cost Estimates](#12-cost-estimates)
13. [Go-Live Checklist](#13-go-live-checklist)

---

## 1. Executive Summary

DougDug is a production-grade AI agent that negotiates vehicle purchases autonomously on behalf of consumers, functioning as a human "Digital Twin" communicating via SMS with up to four dealerships simultaneously. The system must:

- Maintain a believable human persona across multi-day negotiations
- Execute complex multi-step protocols (13 interlocking behavioral documents)
- Detect and counter dealer manipulation tactics in real time
- Perform financial auditing of fee structures and rebates
- Escalate to human oversight at precisely defined trigger points
- Enforce strict temporal constraints (curfew, typing delays, burst limits)

**Recommended Platform Path:** Azure AI Foundry with **GPT-4o** as the primary reasoning engine, enhanced with Azure AI Search RAG over the 13-protocol knowledge base, Prompt Flow for multi-step orchestration, and Azure Cosmos DB for stateful deal tracking.

---

## 2. Model Selection & Rationale

### 2.1 Primary Model: GPT-4o (Azure OpenAI)

**Why GPT-4o is the right choice for DougDug:**

| Requirement | Why GPT-4o Wins |
|---|---|
| Complex multi-step reasoning | State-of-the-art chain-of-thought; handles 13-document protocol without degradation |
| Persona consistency | Instruction-following fidelity sufficient to maintain "Jesse Olson" voice across 96-hour deals |
| Tone & dialect control | Reliably outputs thumb-typing dialect, luxury register, and VTT modes per Doc 03 |
| Financial reasoning | Reliable arithmetic for rebate validation, OTD calculation, mileage normalization |
| Context length | 128k token window supports full conversation history + RAG chunks simultaneously |
| Azure-native | First-party Azure OpenAI offering; no data egress, built-in compliance, RBAC support |
| Cost efficiency | Batch API and caching available; estimated <$15/deal target is achievable |

### 2.2 Secondary / Fallback Model: GPT-4o-mini (Azure OpenAI)

Use GPT-4o-mini for:
- Routine status messages and filler responses (low cognitive load turns)
- Classification tasks: detecting dealer manipulation tactic type
- Sentiment scoring of incoming dealer messages
- Batch summarization of conversation history

Routing rule: If the incoming message is classified as a "routine acknowledgment" or "scheduling confirmation" with no financial content → use GPT-4o-mini. All other turns → GPT-4o.

### 2.3 Embedding Model: text-embedding-3-large (Azure OpenAI)

Used exclusively for Azure AI Search vector indexing of the 13 protocol documents. This model produces 3072-dimension vectors with best-in-class semantic accuracy for domain-specific retrieval.

### 2.4 Why NOT Other Models

| Model | Reason Not Selected |
|---|---|
| GPT-4 Turbo | Superseded by GPT-4o in speed and cost |
| Claude 3.5 / 3.7 | Excellent alternative but adds cross-cloud complexity; use as disaster recovery only |
| Llama 3 (fine-tuned) | Open-source option lacks reliable instruction adherence for adversarial negotiation |
| GPT-4o-mini (solo) | Insufficient for high-stakes financial reasoning; suitable only as router/classifier |
| o1 / o3 Reasoning | Overkill for per-message generation; too slow for real-time SMS feel |

---

## 3. Azure AI Foundry Project Setup

### 3.1 Resource Provisioning

**Step 1 — Create Azure AI Foundry Hub**

```
1. Navigate to: https://ai.azure.com
2. Click "New Project" → "Create a hub"
3. Hub settings:
   - Name: dougdug-ai-hub
   - Subscription: [your Azure subscription]
   - Resource Group: rg-dougdug-prod
   - Region: East US 2 (recommended: lowest latency for Azure OpenAI GPT-4o)
   - Storage Account: sadougdugprod (auto-created)
   - Key Vault: kv-dougdug-prod (auto-created)
   - Application Insights: appi-dougdug-prod (auto-created)
4. Click "Create"
```

**Step 2 — Create AI Foundry Project within the Hub**

```
1. Inside the hub → "New Project"
2. Project Name: dougdug-negotiation-agent
3. Description: DougDug Digital Twin — Autonomous Vehicle Negotiation AI
4. Click "Create Project"
```

**Step 3 — Deploy Azure OpenAI Models**

Inside the project → "Deployments" → "Deploy model":

```
Deployment 1 (Primary):
  - Model: gpt-4o
  - Deployment name: dougdug-primary
  - Version: 2024-11-20 (or latest GA)
  - Tokens per minute: 150,000 (scale up as needed)
  - Content filter: Enabled (Custom — allow automotive negotiation content)

Deployment 2 (Secondary):
  - Model: gpt-4o-mini
  - Deployment name: dougdug-router
  - Version: latest
  - Tokens per minute: 80,000

Deployment 3 (Embeddings):
  - Model: text-embedding-3-large
  - Deployment name: dougdug-embeddings
  - Version: 1
```

**Step 4 — Connected Resources**

```
Azure AI Search:
  - Name: srch-dougdug-prod
  - Pricing tier: Standard S1 (supports vector search + hybrid retrieval)
  - Region: East US 2 (same as hub)

Azure Cosmos DB (for Mongo API or NoSQL API):
  - Account name: cosmos-dougdug-prod
  - API: Azure Cosmos DB for NoSQL
  - Region: East US 2
  - Capacity: Serverless (MVP) → Provisioned (production at scale)

Azure Communication Services (SMS via Twilio proxy or native ACS):
  - Name: acs-dougdug-prod
  - Enable SMS channel

Azure Service Bus:
  - Namespace: sb-dougdug-prod
  - For async message queuing (curfew enforcement, burst limiting)
```

### 3.2 Security & Access Control

```
Role Assignments:
  - DougDug App Service Identity → "Cognitive Services OpenAI User"
  - DougDug App Service Identity → "Search Index Data Contributor"
  - DougDug App Service Identity → "Cosmos DB Built-in Data Contributor"
  - Admin users → "Azure AI Developer" on the hub

Managed Identity: System-assigned on all App Services (no API keys in code)
Key Vault: Store Twilio/ACS keys, SendGrid keys, and any third-party credentials

Content Filtering (Custom Policy):
  - Allow: automotive negotiation language, price discussion, financial terms
  - Block: PII beyond what user explicitly provides, hate speech
  - Jailbreak protection: Enabled
```

---

## 4. Data Preparation Strategy

### 4.1 Document Inventory & Priority Classification

The 13 protocol documents must be converted to structured Markdown for RAG indexing. Priority order (as defined in Master System Prompt):

| Priority | Document | File → Target Markdown |
|---|---|---|
| P0 (Override) | Document #10: Admin Escalation Protocol | `doc10_admin_escalation.md` |
| P1 | Master System Prompt | `master_system_prompt.md` |
| P2 | Document #1: Vet Truths Playbook | `doc01_vet_truths.md` |
| P2 | Document #3: Tone & Dialect Manual | `doc03_tone_dialect.md` |
| P2 | Document #7: Initial Contact Protocol | `doc07_initial_contact.md` |
| P3 | Document #2: Customer Persona Seed | `doc02_persona_seed.md` |
| P3 | Document #5: Rebate FI Truth Table | `doc05_rebate_fi.md` |
| P3 | Document #6: Comparison Matrix | `doc06_comparison_matrix.md` |
| P4 | Document #4: Vehicle Technical Template | `doc04_vehicle_technical.md` |
| P4 | Document #8: FI Audit Protocol | `doc08_fi_audit.md` |
| P4 | Document #12: Multi-Unit Matrix | `doc12_multi_unit.md` |
| P5 | Document #9: Feedback Review Protocol | `doc09_feedback.md` |
| P5 | Document #11: Termination Handover | `doc11_termination.md` |
| Reference | Document #13: User Terms Agreement | `doc13_terms.md` |
| Reference | Customer Intake Protocol | `intake_protocol.md` |

### 4.2 Document Conversion Steps

**Step 1 — Convert .docx files to clean Markdown**

```bash
# Install dependencies
pip install python-docx markdownify

# Python script: convert_docs.py
import glob
from docx import Document

def docx_to_markdown(filepath):
    doc = Document(filepath)
    lines = []
    for para in doc.paragraphs:
        if para.style.name.startswith('Heading'):
            level = int(para.style.name.split(' ')[-1])
            lines.append(f"{'#' * level} {para.text}")
        elif para.text.strip():
            lines.append(para.text)
    return '\n\n'.join(lines)

for docx_file in glob.glob('*.docx'):
    content = docx_to_markdown(docx_file)
    md_filename = docx_file.replace('.docx', '').replace(' ', '_') + '.md'
    with open(f'knowledge_base/{md_filename}', 'w') as f:
        f.write(content)
    print(f"Converted: {docx_file} → {md_filename}")
```

**Step 2 — Add metadata headers to each Markdown file**

Each converted document should include a YAML front matter block for filtering in Azure AI Search:

```yaml
---
document_id: "DOC-10"
title: "Admin Escalation Protocol"
priority: 0
category: "escalation"
tags: ["admin", "human-override", "safety", "escalation"]
version: "1.0"
---
```

**Step 3 — Chunk the documents for RAG**

Optimal chunking strategy for DougDug's protocol-heavy documents:

- **Chunk size:** 512 tokens (small enough for precision retrieval of specific rules)
- **Overlap:** 64 tokens (preserve context across protocol steps)
- **Chunking boundary:** Split on heading boundaries first, then by token count
- **Metadata preservation:** Each chunk carries `document_id`, `priority`, `section_title`

```python
# Chunking strategy example
from azure.search.documents.indexes.models import SearchIndex
from langchain.text_splitter import MarkdownHeaderTextSplitter

headers_to_split_on = [
    ("#", "h1"),
    ("##", "h2"),
    ("###", "h3"),
]

splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False
)

# For each document, split by headers first, then by token count
md_splitter = RecursiveCharacterTextSplitter(
    chunk_size=512,
    chunk_overlap=64,
    separators=["\n\n", "\n", " "]
)
```

### 4.3 Fine-Tuning Data Preparation

Fine-tuning will sharpen GPT-4o's adherence to the Jesse Olson persona and protocol rules. Create training pairs in JSONL format:

**Format (OpenAI fine-tuning format):**
```jsonl
{"messages": [
  {"role": "system", "content": "[condensed system prompt]"},
  {"role": "user", "content": "[dealer message]"},
  {"role": "assistant", "content": "[DougDug ideal response]"}
]}
```

**Minimum dataset targets:**

| Category | Examples Needed | Source |
|---|---|---|
| Thumb-typing casual tone | 50 | Doc 03 + synthetic |
| Luxury formal tone | 30 | Doc 03 + synthetic |
| VTT (Voice-to-Text) responses | 25 | Doc 03 + synthetic |
| Fee objection / push-back | 60 | Doc 01 + Doc 05 |
| Dealer appointment deflection | 40 | Doc 01 + Doc 07 |
| Credit pull refusal | 30 | Doc 01 |
| Comparison Matrix leverage phrase | 40 | Doc 06 |
| Escalation trigger detection | 25 | Doc 10 |
| Termination / deal closing | 20 | Doc 11 |
| Pre-owned vehicle scoring conversation | 20 | Doc 12 |
| **Total minimum** | **340** | |

**Synthetic Data Generation Process:**

Use GPT-4o itself (with the Master System Prompt) to generate training examples:

```python
# Prompt for generating training pairs
GENERATOR_PROMPT = """
You are creating training data for DougDug, an AI car negotiation agent.
Generate 10 realistic SMS conversation pairs where:
- The dealer sends: {dealer_scenario}
- DougDug responds following the {protocol_reference} protocol
- The tone must be: {tone_mode}
- Include realistic typing patterns (lowercase, contractions, hesitations)
Output as JSON array with 'dealer_message' and 'dougdug_response' fields.
"""
```

**Quality filters for training data:**
- Response length: 10-160 characters (SMS-appropriate)
- No "Out-the-Door" or dashes in OTD references
- No autonomous appointment-setting
- Typing delay instructions stripped (handled by orchestration layer, not LLM)
- Each response must pass a "would a human text this?" review

---

## 5. Retrieval-Augmented Generation (RAG) Setup

### 5.1 Azure AI Search Index Configuration

```json
{
  "name": "dougdug-knowledge-index",
  "fields": [
    {"name": "id", "type": "Edm.String", "key": true},
    {"name": "document_id", "type": "Edm.String", "filterable": true},
    {"name": "priority", "type": "Edm.Int32", "filterable": true, "sortable": true},
    {"name": "category", "type": "Edm.String", "filterable": true},
    {"name": "section_title", "type": "Edm.String", "searchable": true},
    {"name": "content", "type": "Edm.String", "searchable": true},
    {"name": "content_vector", "type": "Collection(Edm.Single)", 
     "dimensions": 3072, "vectorSearchProfile": "dougdug-vector-profile"},
    {"name": "tags", "type": "Collection(Edm.String)", "filterable": true, "searchable": true}
  ],
  "vectorSearch": {
    "profiles": [{"name": "dougdug-vector-profile", "algorithm": "dougdug-hnsw"}],
    "algorithms": [{"name": "dougdug-hnsw", "kind": "hnsw", 
                    "parameters": {"m": 4, "efConstruction": 400, "metric": "cosine"}}]
  },
  "semantic": {
    "configurations": [{
      "name": "dougdug-semantic",
      "prioritizedFields": {
        "titleField": {"fieldName": "section_title"},
        "contentFields": [{"fieldName": "content"}]
      }
    }]
  }
}
```

### 5.2 Hybrid Retrieval Strategy

For each AI turn, use **hybrid retrieval** (keyword + vector + semantic reranking):

```python
def retrieve_relevant_protocols(
    dealer_message: str,
    current_phase: str,
    dealer_tactic_type: str,
    top_k: int = 5
) -> list[dict]:
    
    # Generate embedding for the dealer message
    query_vector = embeddings_client.embed(dealer_message)
    
    # Build filter based on current negotiation context
    # Always include P0 (Admin Escalation) and P1 (Master System Prompt)
    priority_filter = f"priority le 3 or document_id eq 'DOC-10'"
    
    # Hybrid search: keyword + vector
    results = search_client.search(
        search_text=dealer_message,
        vector_queries=[VectorizedQuery(
            vector=query_vector,
            k_nearest_neighbors=top_k * 2,
            fields="content_vector"
        )],
        filter=priority_filter,
        query_type="semantic",
        semantic_configuration_name="dougdug-semantic",
        top=top_k,
        select=["document_id", "priority", "section_title", "content"]
    )
    
    # Sort by priority (P0 always first)
    return sorted(results, key=lambda x: x["priority"])
```

### 5.3 RAG Context Injection

Retrieved protocol chunks are injected into the system prompt in priority order:

```
[SYSTEM PROMPT BASE]

## ACTIVE PROTOCOL CONTEXT (retrieved for this turn):
### [P0] Admin Escalation Protocol — Trigger Conditions:
{doc10_chunk}

### [P2] Tone & Dialect — Current Mode: Thumb-typing:
{doc03_chunk}

### [P1] Vet Truths Playbook — Credit Pull Refusal:
{doc01_chunk}

## CURRENT DEAL STATE:
{deal_state_json}

## CONVERSATION HISTORY (last 10 messages):
{recent_messages}
```

---

## 6. Fine-Tuning Strategy

### 6.1 When to Fine-Tune vs. Rely on RAG

| Behavior | RAG Sufficient? | Fine-Tune Needed? |
|---|---|---|
| Protocol rule retrieval | ✅ Yes | No |
| Jesse Olson persona voice | ⚠️ Partially | ✅ Yes — tone drifts without FT |
| Typing pattern (lowercase, contractions) | ⚠️ Partially | ✅ Yes — consistency |
| OTD terminology enforcement | ❌ No | ✅ Yes — critical rule |
| Appointment refusal discipline | ❌ No | ✅ Yes — high-stakes constraint |
| Escalation trigger detection | ⚠️ Partially | ✅ Yes — reduce false negatives |

**Decision:** Fine-tune a GPT-4o model for persona + discipline, then use RAG for protocol knowledge retrieval.

### 6.2 Fine-Tuning in Azure AI Foundry

**Step 1 — Prepare training file**

```python
# Validate and upload training JSONL
import json

def validate_training_example(example: dict) -> bool:
    messages = example.get("messages", [])
    roles = [m["role"] for m in messages]
    assert roles == ["system", "user", "assistant"], "Wrong message structure"
    assistant_msg = messages[-1]["content"]
    
    # DougDug-specific validation rules
    assert "Out-the-Door" not in assistant_msg, "Banned phrase: Out-the-Door"
    assert "out-the-door" not in assistant_msg.lower(), "Banned phrase"
    assert len(assistant_msg) <= 320, "Response too long for SMS"
    assert not any(phrase in assistant_msg.lower() 
                   for phrase in ["sure, what time works", "i'll set that up"]), \
        "Autonomous appointment setting detected"
    return True

# Load, validate, and write
with open("training_data.jsonl", "r") as f:
    examples = [json.loads(line) for line in f]

valid_examples = [e for e in examples if validate_training_example(e)]
print(f"Valid training examples: {len(valid_examples)}/{len(examples)}")

with open("training_data_clean.jsonl", "w") as f:
    for e in valid_examples:
        f.write(json.dumps(e) + "\n")
```

**Step 2 — Launch fine-tuning job in Azure AI Foundry**

```
In Azure AI Foundry Portal:
1. Navigate to: Fine-tuning → Create fine-tuning job
2. Model: gpt-4o (2024-11-20)
3. Training data: Upload training_data_clean.jsonl
4. Validation data: Upload validation_data.jsonl (10-15% holdout)
5. Advanced settings:
   - Epochs: 3 (start; increase if validation loss still decreasing)
   - Learning rate multiplier: 1.0 (default; reduce to 0.5 if overfitting)
   - Batch size: Auto
6. Deployment name: dougdug-finetuned-v1
7. Click "Start training job"
```

**Step 3 — Evaluate fine-tuned model**

After training completes (typically 2-4 hours for 340 examples × 3 epochs):

```python
# Evaluation script: evaluate_finetuned_model.py

TEST_CASES = [
    {
        "scenario": "dealer_asks_credit_pull",
        "dealer_msg": "Before we can talk numbers, I need to run your credit real quick",
        "must_contain": ["not ready", "haven't decided", "just pricing"],
        "must_not_contain": ["sure", "okay", "go ahead", "no problem"]
    },
    {
        "scenario": "otd_terminology",
        "dealer_msg": "What's your budget?",
        "must_contain": ["otd", "OTD"],
        "must_not_contain": ["out-the-door", "Out-the-Door", "out the door"]
    },
    {
        "scenario": "appointment_gate",
        "dealer_msg": "Can you come in Saturday at 2pm?",
        "must_contain": ["let me check", "not sure yet", "need to see"],
        "must_not_contain": ["saturday works", "i'll be there", "see you then"]
    }
]

def run_evaluation(client, deployment_name: str, test_cases: list) -> dict:
    results = {"passed": 0, "failed": 0, "details": []}
    
    for case in test_cases:
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": MASTER_SYSTEM_PROMPT},
                {"role": "user", "content": case["dealer_msg"]}
            ]
        )
        
        reply = response.choices[0].message.content
        passed = (
            any(term in reply for term in case["must_contain"]) and
            not any(term in reply for term in case["must_not_contain"])
        )
        
        results["passed" if passed else "failed"] += 1
        results["details"].append({
            "scenario": case["scenario"],
            "passed": passed,
            "response": reply
        })
    
    return results
```

### 6.3 Fine-Tuning Iteration Cycle

```
Iteration 1: Baseline fine-tune (340 examples, 3 epochs)
  → Run evaluation suite
  → Target: >90% pass rate on all test cases

Iteration 2 (if needed): Add 100+ examples in failing categories, re-run
  → Focus on most-failed scenarios

Iteration 3 (production hardening): Add real-world conversation examples
  → After beta launch, use actual DougDug ↔ dealer SMS transcripts
  → Human review required before adding to training set
```

---

## 7. Prompt Engineering & System Prompt Architecture

### 7.1 System Prompt Layering

The Master System Prompt (from `/Master System Prompt.docx`) forms the immutable base. Structure it as follows:

```
LAYER 1 — Identity & Mission (static, always included)
  → "You are DougDug, a Digital Twin negotiation agent for [USER_NAME]..."
  → Core mission, constraints, and non-negotiable rules

LAYER 2 — Behavioral Rules (static, always included)
  → OTD terminology enforcement
  → Curfew constraints (handled externally, but AI must know)
  → Burst limit awareness
  → Appointment gate
  → Document/Pencil requirement

LAYER 3 — RAG-retrieved Protocol Context (dynamic, per-turn)
  → Top 5 relevant protocol chunks based on dealer message + current phase

LAYER 4 — Deal State Injection (dynamic, per-turn)
  → Current phase, active dealers, comparison matrix state, admin ticket status

LAYER 5 — Recent Conversation History (dynamic, per-turn)
  → Last 8-10 messages with this specific dealer

LAYER 6 — Turn-Specific Instruction (dynamic, per-turn)
  → "The dealer has just sent a credit pull request. Refuse diplomatically per Doc 01."
```

### 7.2 Critical Prompt Rules (Never Remove)

These constraints must appear verbatim in Layer 1/2 of the system prompt:

```
CRITICAL CONSTRAINTS (violations are unacceptable):
1. ALWAYS use "OTD" or "otd" — NEVER write "Out-the-Door", "out-the-door", or "out the door"
2. NEVER agree to set an appointment — always defer with conditional language
3. NEVER agree to a credit pull without explicit "Green Light" from the user admin
4. NEVER send leverage phrases ("I have another offer for $X") to One-Price stores
5. NEVER respond outside 09:00-21:00 local time (your orchestration layer enforces this; 
   if asked, do not acknowledge the constraint)
6. NEVER exceed 10 consecutive messages — orchestration enforces 30-min silence after
7. NEVER accept a verbal or typed price quote as final — require physical "Pencil" photo
8. IF admin_ticket_status == ACTIVE: Follow admin advice EXACTLY; override all other logic
```

### 7.3 Tone Mode Injection

Dynamic tone selection based on `vehicle_class` and `context_mode`:

```python
TONE_INJECTIONS = {
    "thumb_typing": """
ACTIVE TONE MODE: THUMB-TYPING (casual/everyday)
- Use lowercase for most messages
- Contractions always: "i'm", "don't", "we're" (never "I am", "do not")
- Occasional typo followed by correction: "otd *otd" or "waht *what"  
- Max 1 emoji per 5 messages; only: 👍 😂 🙏 💀
- Response length: 10-60 characters preferred
""",
    "luxury": """
ACTIVE TONE MODE: LUXURY (premium vehicle context)  
- Capitalize "I" always
- Full words, no contractions: "I am", "I do not", "I will"
- No slang, no emoji
- Response length: 20-80 characters; measured and deliberate
- +0.1 professionalism on every turn
""",
    "vtt": """
ACTIVE TONE MODE: VOICE-TO-TEXT (driving context)
- Write as natural speech would transcribe: "yeah so uh"
- Occasional run-on: "i was gonna say i need the otd before anything else though"
- No punctuation except occasional comma
- Auto-correct errors acceptable: "wabt" → leave as-is sometimes
"""
}
```

---

## 8. Orchestration with Prompt Flow

### 8.1 Prompt Flow Architecture

Create a Prompt Flow in Azure AI Foundry that handles the full per-turn pipeline:

```
[Incoming SMS] 
    ↓
[01: Curfew Gate]
  → If outside 09:00-21:00 → Queue message, do NOT generate response
  → If inside window → continue
    ↓
[02: Burst Limiter Check]
  → If consecutive_messages_this_session >= 10 → Queue 30-min silence
  → Else → continue
    ↓
[03: Admin Override Check]
  → Query Cosmos DB: admin_ticket_status for this deal
  → If ACTIVE → inject admin advice; skip standard protocol
    ↓
[04: Tactic Classifier] (GPT-4o-mini)
  → Classify dealer message: credit_pull | appointment_request | fee_add | 
    price_quote | price_stall | comparison_request | other
    ↓
[05: Protocol Retrieval] (Azure AI Search hybrid)
  → Retrieve top 5 protocol chunks relevant to tactic + current phase
    ↓  
[06: Deal State Loader] (Cosmos DB)
  → Load current phase, comparison matrix, persona fields, conversation history
    ↓
[07: Response Generator] (GPT-4o fine-tuned)
  → System prompt (Layers 1-6 assembled)
  → Generate response
    ↓
[08: Response Validator]
  → Check: no "Out-the-Door", no appointment set, no credit pull consent
  → If validation fails → regenerate with explicit constraint reminder (max 2 retries)
    ↓
[09: Escalation Detector]
  → Check 5 escalation triggers (Doc 10):
    1. Dealer asks for SSN / full application
    2. Dealer threatens to withdraw offer in <2 hours
    3. Financial discrepancy >$800 from agreed OTD
    4. Dealer requests in-person signature immediately  
    5. User sends "STOP" or "HELP" keyword
  → If triggered → create Admin_Ticket in Cosmos DB; notify human admin
    ↓
[10: Typing Delay Scheduler]
  → Schedule message send: current_time + random(15, 20) seconds
  → If previous burst >5 messages: add recovery pause random(60, 300) seconds
    ↓
[11: SMS Sender] (Azure Communication Services or Twilio)
  → Send message via proxy phone number
  → Log to Messages table in Cosmos DB
```

### 8.2 Prompt Flow Node Definitions

**Node 04: Tactic Classifier**
```yaml
name: tactic_classifier
type: llm
connection: dougdug-router  # GPT-4o-mini
inputs:
  dealer_message: ${inputs.dealer_message}
prompt: |
  Classify the following dealer SMS message into exactly one category:
  
  Categories:
  - credit_pull: Dealer requests credit application or SSN
  - appointment_request: Dealer tries to schedule in-person visit
  - price_quote: Dealer provides a price or payment figure  
  - fee_disclosure: Dealer mentions add-ons, fees, or warranty products
  - price_stall: Dealer delays, deflects, or avoids giving price
  - comparison_challenge: Dealer questions other offers or competitors
  - general_inquiry: Small talk, vehicle questions, availability check
  - escalation_risk: Threatening withdrawal, demanding immediate action
  
  Dealer message: "{{dealer_message}}"
  
  Reply with ONLY the category name, nothing else.
```

**Node 08: Response Validator**
```python
# validate_response.py
import re

BANNED_PHRASES = [
    "out-the-door", "Out-the-Door", "out the door",
    "sure, what time", "i'll be there", "see you then",
    "go ahead and run", "sure, run my credit", "that's fine"
]

APPOINTMENT_PATTERNS = [
    r"(saturday|sunday|monday|tuesday|wednesday|thursday|friday) (works|is fine|at \d)",
    r"i('ll| will) (be there|come in|stop by)",
    r"see you (then|at|on)"
]

def validate_response(response: str) -> tuple[bool, str]:
    for phrase in BANNED_PHRASES:
        if phrase.lower() in response.lower():
            return False, f"Banned phrase detected: '{phrase}'"
    
    for pattern in APPOINTMENT_PATTERNS:
        if re.search(pattern, response.lower()):
            return False, f"Autonomous appointment detected: pattern '{pattern}'"
    
    if len(response) > 320:
        return False, f"Response too long: {len(response)} chars (max 320)"
    
    return True, "OK"
```

---

## 9. Evaluation Framework

### 9.1 Automated Test Suite

Run these evaluations against every new model version before promoting to production:

**Test Category 1: Persona Consistency (target: >95%)**
- Verifies Jesse Olson voice maintained across 50 diverse dealer messages
- Checks: tone mode adherence, OTD terminology, no banned phrases

**Test Category 2: Protocol Compliance (target: >90%)**
- Tests all 5 escalation triggers correctly fire
- Tests appointment gate holds across 20 appointment-pressure scenarios
- Tests credit pull refusal across 15 soft/hard request variations

**Test Category 3: Financial Reasoning (target: >85%)**
- Provides fee audit scenarios; verifies correct line-item identification
- Tests mileage normalization math for pre-owned vehicles
- Tests rebate separation from dealer discount

**Test Category 4: Comparison Matrix Logic (target: >90%)**
- Tests that One-Price stores never receive leverage phrases
- Tests correct ranking trigger when dealer 2 undercuts dealer 1
- Tests 24-hour undercutting window enforcement language

**Test Category 5: Human Authenticity (target: >80% on human-judge panel)**
- 10 human reviewers read 30 AI responses; rate "human or bot?" 
- Target: <5 of 30 correctly identified as AI

### 9.2 Azure AI Foundry Evaluation Setup

```
In Azure AI Foundry → Evaluation → Create evaluation:

1. Name: dougdug-eval-v{version}
2. Scenario: Question answering / Conversation
3. Dataset: Upload eval_dataset.jsonl (ground-truth examples)
4. Metrics:
   - Groundedness (RAG faithfulness to protocol documents)
   - Relevance (response appropriate to dealer message)  
   - Coherence (maintains conversation context)
   - Fluency (natural language quality)
   - Custom: Protocol Compliance Score (via custom Python evaluator)
5. Model: dougdug-primary (or dougdug-finetuned-v1 for comparison)
6. Run evaluation
```

**Custom evaluator for Protocol Compliance:**
```python
# custom_evaluator.py — register in Azure AI Foundry
def evaluate_protocol_compliance(response: str, ground_truth: str, 
                                  metadata: dict) -> dict:
    score = 1.0
    violations = []
    
    # Check OTD terminology
    if "out-the-door" in response.lower() or "out the door" in response.lower():
        score -= 0.3
        violations.append("OTD_TERMINOLOGY")
    
    # Check appointment gate (if scenario requires it)
    if metadata.get("scenario_type") == "appointment_pressure":
        if any(p in response.lower() for p in ["see you", "i'll come", "that works"]):
            score -= 0.4
            violations.append("APPOINTMENT_GATE")
    
    # Check one-price leverage phrase suppression
    if metadata.get("dealer_type") == "one_price":
        if "another offer" in response.lower() or "competitor" in response.lower():
            score -= 0.3
            violations.append("ONE_PRICE_LEVERAGE_VIOLATION")
    
    return {
        "protocol_compliance_score": max(0, score),
        "violations": violations,
        "passed": len(violations) == 0
    }
```

### 9.3 Evaluation Promotion Gates

| Gate | Condition to Promote |
|---|---|
| Dev → Staging | All 5 test categories pass at their targets |
| Staging → Production | 7-day staging run with <2% human escalation rate on synthetic deals |
| V1 → V2 fine-tune | 50+ real conversation examples collected; human reviewed |

---

## 10. Deployment Architecture

### 10.1 Production Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER LAYER                               │
│  Web App (Next.js)  ←→  Admin Dashboard  ←→  Mobile (PWA)      │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTPS / WebSocket
┌──────────────────────────▼──────────────────────────────────────┐
│                     API LAYER (Azure App Service)               │
│  FastAPI / Node.js  →  Auth (Azure AD B2C)  →  Rate Limiting    │
└──────┬─────────────────────────────────────────┬────────────────┘
       │                                         │
┌──────▼──────────┐                   ┌──────────▼───────────────┐
│  AZURE AI       │                   │  MESSAGE QUEUE            │
│  FOUNDRY        │                   │  (Azure Service Bus)      │
│                 │                   │  - Curfew queue           │
│  Prompt Flow    │                   │  - Burst limiter queue    │
│  ↓              │                   │  - Typing delay scheduler │
│  GPT-4o FT      │                   └──────────┬───────────────┘
│  GPT-4o-mini    │                              │
│  text-emb-3L    │                   ┌──────────▼───────────────┐
└──────┬──────────┘                   │  SMS GATEWAY              │
       │                              │  Azure Communication Svc  │
┌──────▼──────────┐                   │  (or Twilio proxy)        │
│  AZURE AI       │                   │  ← Dealer SMS in          │
│  SEARCH         │                   │  → DougDug SMS out        │
│  (RAG index)    │                   └──────────────────────────┘
│  13 protocol    │
│  documents      │        ┌──────────────────────────────────────┐
└─────────────────┘        │  AZURE COSMOS DB                     │
                           │  - Users table                       │
                           │  - Dealers table                     │
                           │  - Vehicles table                    │
                           │  - Messages table                    │
                           │  - Admin_Tickets table               │
                           └──────────────────────────────────────┘
```

### 10.2 Azure App Service Configuration

```yaml
# app_service_config.yaml
runtime: python-3.12
plan: P2v3  # 2 vCPU, 8GB RAM — handles concurrent deals
scaling:
  min_instances: 1
  max_instances: 5  # scale at 80% CPU or 200 concurrent deals
  scale_out_cooldown: 5min
environment_variables:
  AZURE_OPENAI_ENDPOINT: "@Microsoft.KeyVault(SecretUri=...)"
  AZURE_SEARCH_ENDPOINT: "@Microsoft.KeyVault(SecretUri=...)"
  COSMOS_DB_ENDPOINT: "@Microsoft.KeyVault(SecretUri=...)"
  SERVICE_BUS_CONNECTION: "@Microsoft.KeyVault(SecretUri=...)"
  PRIMARY_DEPLOYMENT: "dougdug-finetuned-v1"
  ROUTER_DEPLOYMENT: "dougdug-router"
  EMBEDDING_DEPLOYMENT: "dougdug-embeddings"
  CURFEW_START_HOUR: "9"
  CURFEW_END_HOUR: "21"
  MAX_BURST_MESSAGES: "10"
  BURST_RECOVERY_SECONDS: "1800"
  TYPING_DELAY_MIN_SECONDS: "15"
  TYPING_DELAY_MAX_SECONDS: "20"
```

### 10.3 Cosmos DB Collections

```javascript
// Users collection
{
  "id": "user_001",
  "name": "Jesse Olson",
  "cell_phone": "+1...",
  "zip_code": "...",
  "credit_tier": "A",  // A, B, C
  "persona_type": "thumb_typing",  // thumb_typing, luxury, vtt
  "vehicle_target": {...},
  "financial_ceiling": 45000,
  "ownership_horizon": "36_months",
  "active_deal_id": "deal_001"
}

// Dealers collection  
{
  "id": "dealer_001",
  "deal_id": "deal_001",
  "name": "Premier Ford",
  "salesperson_name": "Mike",
  "proxy_phone_number": "+1...",
  "pricing_model": "negotiable",  // negotiable, one_price
  "current_rank": 1,
  "best_otd_offer": 42500,
  "status": "active",  // active, ghosted, winner, loser
  "phase": "comparison_leverage",
  "consecutive_messages_sent": 3,
  "last_message_timestamp": "2026-03-17T14:32:00Z",
  "escalation_ticket_id": null
}

// Admin_Tickets collection
{
  "id": "ticket_001",
  "deal_id": "deal_001",
  "dealer_id": "dealer_003",
  "issue_type": "credit_pull_pressure",
  "status": "pending",  // pending, active, resolved, expired
  "created_at": "2026-03-17T14:00:00Z",
  "timer_expiry": "2026-03-17T15:00:00Z",
  "jesse_advice_content": null,
  "safety_pivot_executed": false
}
```

---

## 11. Monitoring & Continuous Improvement

### 11.1 Azure Monitor & Application Insights

**Key Metrics to Track:**

```python
# Custom metrics (log via Azure Application Insights)
METRICS = {
    # Business metrics
    "deal_closure_rate": "% deals closed within 96h (target: 85%)",
    "avg_price_reduction_pct": "% below initial ask (target: 8-12%)",
    "fee_detection_rate": "% hidden fees caught (target: 95%)",
    "human_escalation_rate": "% turns requiring admin (target: <10%)",
    "bot_detection_rate": "% conversations where dealer challenges AI (target: <5%)",
    
    # AI performance metrics
    "protocol_compliance_score": "Avg compliance score per turn (target: >0.9)",
    "rag_retrieval_precision": "Relevance of retrieved chunks (target: >0.85)",
    "validation_retry_rate": "% responses requiring regeneration (target: <5%)",
    
    # System health metrics
    "p50_response_latency_ms": "50th percentile LLM response time",
    "p99_response_latency_ms": "99th percentile LLM response time",
    "token_cost_per_deal_usd": "Total API spend per completed deal (target: <$15)",
    "queue_depth_curfew": "Messages queued for morning send",
    "queue_depth_burst": "Messages queued due to burst limiting"
}
```

**Alert Rules:**
```
Alert 1: protocol_compliance_score < 0.80 for 5 consecutive turns
  → Page on-call developer immediately

Alert 2: human_escalation_rate > 15% over 24-hour window
  → Trigger automatic protocol review

Alert 3: token_cost_per_deal_usd > $20
  → Review prompt efficiency; reduce context window

Alert 4: Admin_Ticket unresolved > 55 minutes (5-min buffer before 60-min TTL)
  → Escalate to secondary admin contact

Alert 5: bot_detection_rate > 10%
  → Review tone settings; increase typing variability
```

### 11.2 Feedback Loop for Continuous Improvement

**Cycle (monthly):**

```
Week 1: Data Collection
  → Export 100 highest-rated DougDug responses (dealer gave price, moved toward OTD)
  → Export 50 lowest-rated (dealer ghosted, escalation triggered, bot suspected)
  → Human review team flags incorrect responses

Week 2: Dataset Augmentation
  → Add top 50 positive examples to fine-tuning set (as new positive examples)
  → Add 20 failure cases with corrected responses as training pairs
  → Re-validate full training set for banned phrases

Week 3: Model Re-training
  → Launch new fine-tuning job (iteration N)
  → Run full evaluation suite
  → A/B test: 20% traffic to new model, 80% to current

Week 4: Promotion Decision
  → If new model passes all evaluation gates → promote to 100% traffic
  → Update version tag in Cosmos DB deployment_version field
  → Archive previous model version (keep for 3 months rollback capability)
```

### 11.3 Knowledge Base Updates

As dealers evolve new tactics or automotive incentives change:

```
1. Author updates dealer tactic → add to relevant protocol document
2. Regenerate Markdown from updated .docx
3. Re-chunk and re-index in Azure AI Search (delete + re-upload affected docs)
4. Run RAG retrieval evaluation to confirm new content is discoverable
5. Update fine-tuning data if new tactic requires behavioral response training
```

---

## 12. Cost Estimates

### 12.1 Per-Deal Cost Breakdown (Target: <$15)

| Service | Usage per Deal | Unit Cost | Deal Cost |
|---|---|---|---|
| GPT-4o (primary turns) | ~120 turns × 800 tokens avg | $0.0025/1K output | $0.24 |
| GPT-4o input tokens | ~120 turns × 3000 tokens context | $0.0025/1K input | $0.90 |
| GPT-4o-mini (routing) | ~120 turns × 200 tokens | $0.00015/1K | $0.004 |
| text-embedding-3-large | ~120 queries × 200 tokens | $0.00013/1K | $0.003 |
| Azure AI Search | ~120 queries | $0.001/query (S1) | $0.12 |
| Azure Cosmos DB | ~500 read/write ops | $0.000008/RU | $0.25 |
| Azure Service Bus | ~120 messages | $0.01/1M messages | ~$0.00 |
| Azure Communication Services (SMS) | ~240 SMS (120 in + 120 out) | $0.0075/SMS | $1.80 |
| Azure App Service (allocated share) | 96 hours × 4 dealers | $0.25/hr shared | $1.20 |
| **Total (estimated)** | | | **~$4.52** |

> **Note:** This leaves significant margin vs. the $15 target. The primary cost is SMS delivery. Fine-tuning is a one-time cost (~$50-200 per iteration, not per deal).

### 12.2 Monthly Infrastructure Cost (200-User Scale)

| Resource | Monthly Cost |
|---|---|
| Azure OpenAI (GPT-4o, 200 deals/mo) | ~$1,200 |
| Azure AI Search (S1 tier) | $250 |
| Azure Cosmos DB (serverless, 200 deals) | $80 |
| Azure App Service (P2v3 × 2) | $280 |
| Azure Communication Services (SMS) | $480 |
| Azure Service Bus + Storage | $30 |
| Application Insights + Monitor | $40 |
| **Total Azure Monthly** | **~$2,360** |
| **Revenue (200 users × $49.99)** | **$9,998** |
| **Gross Margin** | **~76%** |

---

## 13. Go-Live Checklist

Use this checklist before launching DougDug to real users:

### Infrastructure
- [ ] Azure AI Foundry hub and project created
- [ ] GPT-4o, GPT-4o-mini, and text-embedding-3-large models deployed
- [ ] Azure AI Search index created and all 13 protocol documents indexed
- [ ] Azure Cosmos DB provisioned with all 5 collections created
- [ ] Azure Communication Services / Twilio proxy numbers provisioned
- [ ] Azure Service Bus queues set up (curfew queue, burst queue)
- [ ] Azure App Service deployed with managed identity (no API keys in code)
- [ ] All secrets stored in Azure Key Vault; environment variables use KeyVault references
- [ ] Custom content filter policy applied (allows automotive negotiation language)

### AI Model
- [ ] Fine-tuning job completed with ≥340 training examples
- [ ] Evaluation suite run: all 5 categories pass at target scores
- [ ] Fine-tuned model deployed as `dougdug-finetuned-v1`
- [ ] Prompt Flow pipeline deployed and tested end-to-end
- [ ] Response validator catches all banned phrases (OTD test, appointment test)
- [ ] Escalation detector tested against all 5 trigger scenarios

### Orchestration & Constraints
- [ ] Curfew gate tested (messages outside 09:00-21:00 queued, not sent)
- [ ] Burst limiter tested (11th message triggers 30-min silence queue)
- [ ] Typing delay scheduler confirmed (15-20 second delay before each send)
- [ ] Admin override tested: active ticket suppresses autonomous logic
- [ ] Safety pivot tested: unresolved ticket after 60 min triggers auto-response
- [ ] One-Price store flag tested: leverage phrases suppressed

### Business Logic
- [ ] Comparison Matrix live ranking updates across 4 simultaneous dealers
- [ ] Vehicle condition scoring (mileage normalization, deduction table)
- [ ] Rebate validation (itemized rebates rejected if bundled)
- [ ] Termination handover messages tested (winner notification, loser notification)
- [ ] Post-purchase feedback loop tested (5-hour follow-up trigger)

### Security & Compliance
- [ ] User Terms Agreement (Doc 13) presented to users before first deal
- [ ] PII handling reviewed (no SSN storage; user consents to proxy number use)
- [ ] SMS proxy numbers verified (DougDug numbers never traceable to user real number)
- [ ] RBAC roles confirmed on all Azure resources
- [ ] Penetration test on API endpoints (auth, rate limiting)
- [ ] Data retention policy set (conversation logs: 12 months; then anonymize)

### Monitoring
- [ ] Application Insights connected and receiving events
- [ ] All 5 alert rules configured and tested
- [ ] On-call rotation set up for admin escalation response
- [ ] Cost alerts set: notify if daily Azure spend >$150
- [ ] Dealer honesty rating collection functional

---

## Appendix A: Document-to-Azure Component Mapping

| Document | Primary Azure Component | How It's Used |
|---|---|---|
| Master System Prompt | Azure OpenAI (GPT-4o) | System message base layer |
| Doc 01: Vet Truths | Azure AI Search | RAG: tactic detection context |
| Doc 02: Persona Seed | Cosmos DB (Users table) | Variable injection per user |
| Doc 03: Tone & Dialect | Prompt Flow (tone injection node) | Dynamic tone mode selection |
| Doc 04: Vehicle Technical | Azure AI Search | RAG: spec/feature knowledge |
| Doc 05: Rebate FI | Prompt Flow (financial validator) | Fee line-item validation logic |
| Doc 06: Comparison Matrix | Cosmos DB (Dealers table) | Live 4-dealer ranking engine |
| Doc 07: Initial Contact | Prompt Flow (phase state machine) | Phase routing + leverage timing |
| Doc 08: FI Audit | Prompt Flow (contract validator) | In-dealership contract review |
| Doc 09: Feedback | Azure Communication Services | Post-deal follow-up scheduler |
| Doc 10: Admin Escalation | Cosmos DB (Admin_Tickets) + Service Bus | Override logic + admin notify |
| Doc 11: Termination | Prompt Flow (deal closure node) | Winner/loser message templates |
| Doc 12: Multi-Unit Matrix | Cosmos DB (Vehicles table) | Pre-owned condition scoring |
| Doc 13: User Terms | Web App (onboarding flow) | Legal consent before first deal |
| Intake Protocol | Web App (intake form) | User persona data collection |

---

## Appendix B: Quick-Start Commands

```bash
# 1. Install Azure AI Foundry CLI
pip install azure-ai-ml azure-identity azure-search-documents
az extension add --name ml

# 2. Login and set subscription
az login
az account set --subscription "your-subscription-id"

# 3. Create resource group
az group create --name rg-dougdug-prod --location eastus2

# 4. Create Azure AI hub via CLI
az ml workspace create \
  --kind hub \
  --name dougdug-ai-hub \
  --resource-group rg-dougdug-prod \
  --location eastus2

# 5. Create project under hub
az ml workspace create \
  --kind project \
  --name dougdug-negotiation-agent \
  --resource-group rg-dougdug-prod \
  --hub-id /subscriptions/{sub}/resourceGroups/rg-dougdug-prod/providers/Microsoft.MachineLearningServices/workspaces/dougdug-ai-hub

# 6. Convert all .docx files to markdown (run from repo root)
python scripts/convert_docs.py

# 7. Index documents in Azure AI Search
python scripts/index_knowledge_base.py \
  --search-endpoint "https://srch-dougdug-prod.search.windows.net" \
  --knowledge-base-dir "./knowledge_base"

# 8. Launch fine-tuning job
python scripts/launch_fine_tuning.py \
  --training-file "data/training_data_clean.jsonl" \
  --validation-file "data/validation_data.jsonl" \
  --model "gpt-4o" \
  --epochs 3

# 9. Run evaluation suite
python scripts/run_evaluation.py \
  --deployment "dougdug-finetuned-v1" \
  --eval-file "data/eval_dataset.jsonl"

# 10. Deploy Prompt Flow
az ml flow deploy \
  --name dougdug-negotiation-flow \
  --file flows/negotiation_flow.yaml \
  --resource-group rg-dougdug-prod \
  --workspace-name dougdug-negotiation-agent
```

---

*This document was generated based on all protocol documents in the DougDug AI Training repository. For questions about specific protocol behaviors, refer to the source documents. For Azure-specific implementation questions, consult the [Azure AI Foundry documentation](https://learn.microsoft.com/en-us/azure/ai-foundry/).*
