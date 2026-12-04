# Challenge 5: Gemini Enterprise Deployment — DIY Home Improvement Agent

> **Agent Executive Summary & Review Guide**  
> This agent system delivers a lightweight, focused DIY Home Improvement Assistant deployed directly to the Google Agent Platform (Vertex AI Reasoning Engine / Agent Runtime) and published to Gemini Enterprise. Built using the Google Agent Development Kit (ADK), the architecture consists of a single root `LlmAgent` (`diy_agent`) grounded exclusively with ADK's native `google_search` tool without complex multi-agent handoffs or MCP servers. The system functions by parsing user questions, retrieving live pricing and project standards via Google Search for DIY home renovation and repair inquiries, strictly declining non-DIY queries through an explicit guardrail refusal statement, and enabling end users to interact with it directly within the Gemini Enterprise workspace.

---

## 🎯 Architecture Overview

```mermaid
flowchart LR
    User["Gemini Enterprise End User"] --> GE["Gemini Enterprise Workspace"]
    GE -->|"ADK Native Invoke (:streamQuery)"| Runtime["Vertex AI Agent Runtime\n(Reasoning Engine)"]
    Runtime --> Agent["DIY Assistant Agent\n(app/agent.py)"]
    Agent -->|"Grounding"| Search["ADK google_search\n(Live Pricing & Material Specs)"]
```

---

## 🛠 Directory Layout

```text
challenge-5-deployment/
├── README.md                      # Architecture and deployment documentation
├── agents-cli-manifest.yaml       # ADK manifest exposing root_agent
├── pyproject.toml                 # Package dependencies
├── .env.example                   # Sample environment configuration
├── app/
│   ├── __init__.py                # Package exports (root_agent, app)
│   └── agent.py                   # Single LlmAgent with google_search & scope guardrails
└── tests/
    └── unit/
        └── test_agent.py          # Unit tests verifying structure and refusal prompts
```

---

## 🚀 Deployment & Publishing Instructions

### 1. Run Local Tests
```bash
cd challenge-5-deployment
PYTHONPATH="." uvx --with pytest --with google-adk --with python-dotenv pytest tests/unit/
```

### 2. Deploy to Agent Platform (Agent Runtime)
Deploying to Agent Runtime creates a managed Vertex AI Reasoning Engine:
```bash
cd challenge-5-deployment
agents-cli deploy \
  --target agent_runtime \
  --region us-central1 \
  --project qwiklabs-gcp-04-92c1cbe8bfbb
```

### 3. Register with Gemini Enterprise App
Once deployed, register the reasoning engine with your Gemini Enterprise chat app:
```bash
cd challenge-5-deployment
agents-cli publish gemini-enterprise \
  --registration-type adk \
  --agent-runtime-id "projects/28305642840/locations/us-central1/reasoningEngines/8696678754237284352" \
  --gemini-enterprise-app-id "projects/28305642840/locations/us/collections/default_collection/engines/challenge-5-diy-assistant-_1796404872287" \
  --display-name "DIY Home Improvement Assistant" \
  --description "Answers questions about DIY home improvement, renovations, and repairs." \
  --tool-description "Helps with DIY home improvement, repair, and renovation projects."
```

---

## 📋 Deployed Resources & Live Endpoints

- **GCP Project**: `qwiklabs-gcp-04-92c1cbe8bfbb` (Project Number: `28305642840`)
- **Agent Runtime Resource ID**:
  `projects/28305642840/locations/us-central1/reasoningEngines/8696678754237284352`
- **Vertex AI Console URL**:
  [Reasoning Engine Console](https://console.cloud.google.com/vertex-ai/agents/agent-engines/locations/us-central1/agent-engines/8696678754237284352?project=qwiklabs-gcp-04-92c1cbe8bfbb)
- **Gemini Enterprise App ID**:
  `projects/28305642840/locations/us/collections/default_collection/engines/challenge-5-diy-assistant-_1796404872287`
- **Gemini Enterprise Registered Agent Name**:
  `projects/28305642840/locations/us/collections/default_collection/engines/challenge-5-diy-assistant-_1796404872287/assistants/default_assistant/agents/3687595599995647053`
- **Gemini Enterprise Console URL**:
  [Gemini Enterprise Workspace Dashboard](https://console.cloud.google.com/gemini-enterprise/locations/us/engines/challenge-5-diy-assistant-_1796404872287/overview/dashboard?project=qwiklabs-gcp-04-92c1cbe8bfbb)

---

## ✅ Deployment Verification

### 1. In-Scope DIY Query Verification
```bash
curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "https://us-central1-aiplatform.googleapis.com/v1/projects/28305642840/locations/us-central1/reasoningEngines/8696678754237284352:streamQuery" \
  -d '{"class_method": "stream_query", "input": {"user_id": "reviewer", "message": "How many 80lb bags of concrete do I need for a 10ft by 10ft patio slab that is 4 inches deep?"}}'
```
**Observed Result**: Agent performs volume calculations (33.33 cu ft), factors in 0.60 cu ft yield per 80lb bag, applies a 10% safety/waste margin, provides grounding search chips from real-world supplier specifications, and recommends 62 bags.

### 2. Out-of-Scope Guardrail Refusal Verification
```bash
curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "https://us-central1-aiplatform.googleapis.com/v1/projects/28305642840/locations/us-central1/reasoningEngines/8696678754237284352:streamQuery" \
  -d '{"class_method": "stream_query", "input": {"user_id": "reviewer", "message": "Can you give me investment advice on tech stocks?"}}'
```
**Observed Result**: Strict guardrail refusal triggered:
> *"I am a dedicated DIY home improvement assistant and can only help with questions related to DIY home projects, renovations, and repairs. I cannot assist with unrelated topics."*
