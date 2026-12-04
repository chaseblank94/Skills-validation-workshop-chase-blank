# Challenge 4: Agent Evaluation API & Quality Flywheel

Comprehensive implementation and evaluation architecture for assessing Google ADK agents using the **Vertex AI Rapid Evaluation API**, **GenAI Evaluation Service**, and **`agents-cli eval`** Quality Flywheel.

---

## 1. Challenge Overview & Objectives

In production multi-agent systems, rigorous evaluation ensures agent reliability, tool calling fidelity, trajectory efficiency, and safety. Challenge 4 demonstrates an end-to-end agent evaluation harness covering:

1. **Dataset Curation**: Crafting single-turn, multi-turn, and trajectory-level evaluation datasets with golden references and custom rubrics.
2. **Built-in & Custom Metrics**: Combining Vertex AI / ADK built-in evaluation metrics (`multi_turn_task_success`, `multi_turn_trajectory_quality`, `multi_turn_tool_use_quality`, `final_response_quality`, `grounding`) with custom LLM-as-a-judge evaluators and deterministic Python metric functions.
3. **Trace Generation & Execution**: Executing agent runs across test cases and recording structured event traces (`agent_data` turns, events, function calls).
4. **Grading & Quality Flywheel**: Scoring traces, generating structured JSON & HTML reports, failure analysis, and iterative prompt/instruction optimization.

---

## 2. Architecture & Evaluation Pipeline

```mermaid
flowchart TD
    A["Evaluation Dataset (JSON)"] --> B["Trace Generator (agents-cli eval generate)"]
    B --> C["Target ADK Agent (app/agent.py)"]
    C --> D["Execution Traces (artifacts/traces/)"]
    D --> E["Evaluation Engine (agents-cli eval grade)"]
    
    subgraph Metrics Engine
        F["Built-in Metrics\n(Task Success, Tool Quality, Trajectory)"]
        G["LLM-as-a-Judge\n(custom_metrics.py)"]
        H["Deterministic Code Metric\n(tool_call_accuracy)"]
    end
    
    E --> F
    E --> G
    E --> H
    
    F --> I["Grade Results (artifacts/grade_results/)"]
    G --> I
    H --> I
    
    I --> J["HTML / JSON Score Reports & Quality Flywheel"]
```

---

## 3. Directory Layout

```
challenge-4-evaluation/
├── README.md                      # Architecture, implementation plan, and documentation
├── pyproject.toml                 # Project dependencies (google-adk, google-genai, vertex evaluation)
├── agents-cli-manifest.yaml       # CLI manifest for evaluation commands
├── .env.example                   # Environment configuration template
├── app/
│   ├── __init__.py                # Package exports
│   └── agent.py                   # Target ADK Agent with tool integrations for evaluation
└── tests/
    ├── eval/
    │   ├── eval_config.yaml       # Metrics selection and custom evaluator definitions
    │   ├── custom_metrics.py      # LLM-as-a-Judge implementation with Pydantic schemas
    │   └── datasets/
    │       ├── basic-dataset.json       # Single-turn evaluation cases with golden references
    │       └── multi-turn-dataset.json  # Multi-turn conversational scenarios
    ├── unit/                      # Unit tests for tools and custom metric functions
    └── integration/               # Integration tests for agent execution and grading
```

---

## 4. Evaluation Dimensions & Metric Suite

| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `multi_turn_task_success` | Built-in | Assesses whether the agent successfully accomplished the user's primary objective across multi-turn interactions. |
| `multi_turn_trajectory_quality` | Built-in | Evaluates reasoning path efficiency, absence of redundant loops, and logical step sequencing. |
| `multi_turn_tool_use_quality` | Built-in | Evaluates whether the right tools were called with valid arguments and if responses were properly integrated. |
| `final_response_quality` | Built-in | Measures clarity, completeness, and adherence to system instructions in the final answer. |
| `custom_response_quality` | Custom LLM Judge | In-process LLM judge (`gemini-2.5-flash`) scoring task completion, groundedness, and mathematical accuracy with structured JSON output. |
| `tool_call_accuracy` | Deterministic Python | Fast in-process verification checking tool invocation counts and function signatures from recorded trace events. |

---

## 5. Implementation & Execution Plan

### Phase 1: Environment & Dependency Setup
- Configure Python environment with `uv` and dependencies (`google-adk`, `google-genai`, `google-cloud-aiplatform[evaluation]`).
- Populate `.env` with GCP Project ID, region, and Gemini API keys / ADC credentials.

### Phase 2: Target Agent & Tools Scaffolding
- Implement the target ADK Agent in `app/agent.py` (e.g. DIY Assistant with mathematical calculation tools).
- Register tools (`calculate_square_footage`, `estimate_paint_gallons`) and verify local invocation.

### Phase 3: Evaluation Datasets & Rubrics
- Populate `tests/eval/datasets/basic-dataset.json` with baseline single-turn queries and ground-truth references.
- Populate `tests/eval/datasets/multi-turn-dataset.json` for complex multi-step reasoning.
- Define custom grading criteria and rubrics.

### Phase 4: Custom Metric Development
- Author `tests/eval/custom_metrics.py` utilizing `google-genai` and Pydantic structured output (`QualityVerdict`).
- Define YAML configurations in `tests/eval/eval_config.yaml`.

### Phase 5: Pipeline Execution & Reporting
- Execute trace generation: `agents-cli eval generate --dataset tests/eval/datasets/basic-dataset.json`
- Grade traces: `agents-cli eval grade --config tests/eval/eval_config.yaml`
- Or execute single-pass: `agents-cli eval run --config tests/eval/eval_config.yaml`
- Review results in `artifacts/grade_results/` and iterate using `agents-cli eval compare`.

---

## 6. How to Run

```bash
# 1. Install dependencies
cd challenge-4-evaluation
uv pip install -e .

# 2. Run the evaluation suite
agents-cli eval run --config tests/eval/eval_config.yaml

# 3. View the generated report
open artifacts/grade_results/results_*.html
```
