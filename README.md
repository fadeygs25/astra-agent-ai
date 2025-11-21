# Astra Agent AI

Agentic automation system - Core AI engine for processing workflows.

## Architecture

```
Input → Ingestion → Agent → RAG → Guardrails → Output
                        ↓
                   Exception Handler
```

## Project Structure

```
astra-agent-ai/
├── src/
│   ├── ingestion/          # Input processing (email, webhook, PDF)
│   ├── agent/              # Agent core (task planner, tool calling, validation)
│   ├── rag/                # RAG system (knowledge base, retrieval, citations)
│   ├── guardrails/         # Safety & compliance (PII, rules, schema)
│   ├── exception/          # Exception detection & handling
│   ├── models/              # Data models
│   ├── utils/               # Utilities
│   └── config/              # Configuration
├── tests/                   # Tests
├── data/                    # Data storage
│   ├── knowledge_base/      # RAG documents
│   └── test_cases/          # Test cases
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Setup environment:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Run tests:**
```bash
pytest tests/
```

## Development

### Phase 2 - Week 3: Ingestion & Foundation
- [ ] Email ingestion
- [ ] Webhook ingestion
- [ ] PDF processing
- [ ] Output schema
- [ ] Testbench

### Phase 2 - Week 4: Agent & RAG
- [ ] Task planner
- [ ] Tool calling
- [ ] Validation layer
- [ ] Knowledge base
- [ ] RAG retrieval

### Phase 2 - Week 5: Guardrails & Exception
- [ ] PII masking
- [ ] Rule-based approval
- [ ] Schema guard
- [ ] Exception console

## Documentation

See `/doc` folder for detailed guides:
- `23_ingestion_guide.md` - Ingestion implementation
- `24_agent_architecture_guide.md` - Agent architecture
- `25_rag_implementation_guide.md` - RAG implementation
- `26_guardrails_guide.md` - Guardrails implementation
- `27_exception_console_guide.md` - Exception console

