# Observability — Design Plan

**Repo**: https://github.com/blarghonk-ai/Observability
**Tagline**: "We touch everything. We store nothing. We tell the truth."

---

## Vision

A quantum-inspired enterprise observer that starts from a single connection, ripples outward through an enterprise following semantic context, and achieves "equilibrium" — complete contextual understanding — before forgetting everything except the relationship fingerprint.

The tool is not a scanner. It is an **observer**. The act of observation is the service.

---

## Core Philosophy

### The Lake Metaphor
- The enterprise is a still lake — systems, data, processes, connections all exist but are unmapped
- A connection is the rock thrown in — context determines the ripples
- Ripples = discovery following meaning, not just topology
- Equilibrium = no unanswered questions remain

### Quantum Entanglement Principle
- Memory lives in the **relationship**, not in the tool
- The tool leaves a cryptographic marker (UUID) in each system it touches
- That marker alone is meaningless — combined with the observer, recognition is instant
- "Always remembers when seen, not when not seen"
- The observer effect: the enterprise's state is only known in the moment of observation

### Semantic Completeness
- Traditional tools ask: "What can I find?"
- This tool asks: "Do I know everything there is to know?"
- Stops only when it has no remaining unanswered questions
- Each answer generates new hypotheses to test

### Zero Storage, Zero Cost
- No sensitive data ever stored
- Only persists: cryptographic fingerprints (hashes) + connection configs (encrypted, customer-side)
- In-session knowledge lives in LLM context window (working memory)
- Session ends → context dissolves → only the entanglement marker remains
- HuggingFace local models for classification → free inference
- Claude API only for high-level reasoning → minimal cost

---

## Architecture — Three Layers

### Layer 1: The Ripple Engine (Discovery)
The core discovery loop. Semantic, not topological.

```
Connect to system
  → Extract: schema, metadata, data samples, configs, logs
  → Reason: "Given what I know, what questions remain unanswered?"
  → Generate hypotheses: "This system likely connects to X, Y, Z"
  → Test hypotheses → follow confirmed connections
  → Repeat until no open questions remain
  → Leave entanglement marker
  → Session ends → context dissolves
```

Key behaviors:
- Starts from ANY single connection — no pre-configuration required
- Understands meaning, not just structure (semantic classification)
- Knows when it's done (equilibrium condition)
- Re-ripples when change is detected (hash mismatch on marker)

### Layer 2: The Lake (Ephemeral Knowledge Graph)
In-memory graph built during a session. Never persisted.

What lives here during a session:
- All discovered systems and their relationships
- Classified data fields (PII, PCI, PHI, secrets, etc.)
- Open questions and hypotheses
- Access patterns and permissions
- Confidence scores on findings

What persists after session ends:
- Entanglement markers (UUID per system, stored in customer's system)
- Content hashes (fingerprints only, no actual data)
- Connection configs (encrypted, stored customer-side)

### Layer 3: The Oracle (Conversational Interface)
Chat UI over the live knowledge graph.

- Answers questions from the graph during active sessions
- Proactively surfaces findings the system thinks the user needs to know
- Does not answer from memory — answers from live observation
- If asked between sessions, re-ripples to answer
- "You asked about MongoDB, but I also found a connected Postgres instance with unencrypted SSNs. You should know."

---

## The Playground

A synthetic enterprise generator for development, testing, and demos.

### How it works
1. User describes a fictional enterprise in natural language
2. Claude generates schema, relationships, data types, and configs
3. Docker Compose spins up real databases/services
4. HuggingFace datasets populate them with realistic synthetic data
5. Faker fills gaps
6. Observer connects and practices

### Example commands
- "Create a fictional healthcare startup with MongoDB patient records and a Stripe integration"
- "Spin up a fintech company with PCI data spread across three databases"
- "Build an e-commerce company with GDPR-relevant customer data"

### Use cases
- **Development**: build and test observer without real customer data
- **Sales demos**: live demo tailored to prospect's industry
- **Customer onboarding**: practice on a synthetic twin before connecting to real systems
- **Connector testing**: validate every new connector before production
- **Edge cases**: nightmare scenarios impossible to find in the wild

### Playground tech
- Docker / Docker Compose — real databases, ephemeral
- HuggingFace `datasets` library — realistic domain-specific data
- Faker.js / Faker-python — gap filling
- LocalStack — synthetic AWS environment
- LLM-generated schemas from natural language

---

## Data Strategy

### HuggingFace — two roles

**Datasets** (populate the playground):
```python
from datasets import load_dataset
dataset = load_dataset("gretelai/synthetic-pii-finance-multilingual")
```
- Healthcare: synthetic patient records
- Fintech: synthetic financial transactions
- E-commerce: product/order/customer data
- PII: realistic names, SSNs, card numbers, addresses

**Models** (free local inference):
- NER models for PII detection (runs locally, zero cost)
- Classification models for data categorization
- Embedding models for semantic similarity
- Only call Claude for high-level reasoning — not for every field classification

---

## Connector Roadmap

| Priority | Connector | Why first |
|---|---|---|
| 1 | GitHub/GitLab | Blueprint of the enterprise — reveals everything before touching live systems |
| 2 | MongoDB | Direct data classification opportunity, common, schema-flexible |
| 3 | PostgreSQL | Most common relational DB, rich schema introspection |
| 4 | AWS / Azure / GCP | Live infrastructure — the full picture |
| 5 | Okta / Azure AD | Identity = every user, every app, every permission |
| 6 | MCP servers / AI agents | Genuinely uncharted — unique market position |

---

## Tech Stack

| Layer | Technology | Reason |
|---|---|---|
| Backend | Python + FastAPI | Best HuggingFace/ML ecosystem, async-native |
| Ripple engine | Python async + networkx | In-memory graph, async crawling |
| Classification | HuggingFace Transformers (local) | Free inference, no API cost |
| Reasoning | Claude API (claude-sonnet-4-6) | High-level context reasoning |
| Playground | Docker Compose + LocalStack | Real systems, ephemeral |
| Synthetic data | HuggingFace datasets + Faker | Realistic, free |
| Frontend | React + TypeScript | Chat interface + session UI |
| Entanglement markers | UUID v4 + SHA-256 hashing | Stored in customer systems only |
| Connection configs | Encrypted JSON, customer-side | Zero server storage |

---

## Build Order (MVP First)

### Phase 1 — Playground (build this first)
- Docker Compose orchestrator
- Natural language → schema generator (Claude)
- HuggingFace dataset loader
- Faker integration
- LocalStack AWS simulator
- 3 synthetic enterprise templates: healthcare, fintech, e-commerce

### Phase 2 — Ripple Engine Core
- Async discovery loop
- Context reasoning layer (Claude)
- Equilibrium detection (open question tracking)
- In-memory graph (networkx)
- Session lifecycle management

### Phase 3 — First Connectors
- GitHub connector (blueprint discovery)
- MongoDB connector (schema + data classification)
- HuggingFace NER for PII/PCI/PHI classification

### Phase 4 — Oracle (Chat Interface)
- React chat UI
- WebSocket for real-time ripple updates
- Proactive surfacing engine
- Session window management (stay warm X minutes, then sleep)

### Phase 5 — Entanglement System
- UUID marker injection per system
- SHA-256 content fingerprinting
- Change detection (hash mismatch → re-ripple)
- Encrypted connection config storage

### Phase 6 — More Connectors
- PostgreSQL, MySQL
- AWS / Azure / GCP
- Okta / Azure AD
- MCP servers / AI agents

### Phase 7 — Rook Integration
- Feed verified findings into Rook as evidence
- Auto-generate controls based on discovered data types
- Surface delta between Rook policies and observed reality

---

## Future: Rook Integration
- Observability discovers ground truth → Rook holds declared policies
- Delta between them = real risk
- Observability auto-generates evidence, findings, and control gaps in Rook
- "Your SOC 2 says you encrypt all PII. I found 3 unencrypted SSN fields."

---

## What Makes This Different

| Traditional tools | Observability |
|---|---|
| You tell it where to scan | Starts anywhere, finds everything |
| Maps topology (what connects to what) | Maps meaning (what does this imply should exist) |
| Stores findings in a database | Stores nothing — memory lives in the observation |
| Stops when scan completes | Stops when it has no more questions |
| Dashboard of findings | Conversational oracle |
| Point-in-time snapshot | Always current — truth lives in source systems |
| Reactive | Proactive — tells you what you needed to ask |
