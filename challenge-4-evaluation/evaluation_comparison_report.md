# Evaluation Comparison Report: Hill-Climbing Iteration Analysis

**Comparison Baseline:** `results_20261203_230352.json` (Run 1)  
**Evaluation Target:** `results_20261204_090010.json` (Run 2)  
**Evaluation Scope:** `challenge-4-evaluation`

---

## 1. Executive Summary & Metric Deltas

In this evaluation cycle, the agent instructions and evaluation rubrics were updated to incorporate supply and cost estimations with concise bulleted outputs.

### Overall Metric Comparison (All 16 Graded Cases)

| Metric | Run 1 Mean | Run 2 Mean | Delta | Direction |
| :--- | :---: | :---: | :---: | :---: |
| **`final_response_quality`** | 2.5000 | **3.2500** | **+0.7500** | 🟢 **Significantly Improved** |
| **`multi_turn_task_success`** | 3.1875 | **3.5000** | **+0.3125** | 🟢 **Improved** |
| **`multi_turn_trajectory_quality`** | 4.1250 | 3.8750 | -0.2500 | 🔴 Slightly Lower |
| **`multi_turn_tool_use_quality`** | 4.3125 | 4.1875 | -0.1250 | 🟡 Marginal Variation |
| **`custom_response_quality`** | 3.5333 | 3.1250 | -0.4083 | 🔴 Slightly Lower |

> [!IMPORTANT]
> **Data Distribution Caveat (Trace Contamination):**  
> `agents-cli eval grade` evaluated all trace files present in `artifacts/traces/`:
> 1. `traces_20261203_232515.json` (**Cases 0–7**): Evaluated against the **updated prompts** with `detailed_instruction`.
> 2. `traces_20261203_225723.json` (**Cases 8–15**): Evaluated from an earlier run using `simple_instruction`, where the agent explicitly refused supplies/cost estimates (*"I can't determine the specific flooring supplies..."*), causing auto-rater 1.0s and 2.0s that dragged down aggregate averages.

### Slice Analysis: Active Agent on Updated Instructions (Cases 0–7)

When isolating the active agent running the updated prompt & instruction set:

| Metric | Run 1 (Cases 0–7) | Run 2 (Cases 0–7) | Delta | Status |
| :--- | :---: | :---: | :---: | :---: |
| **`multi_turn_task_success`** | 4.3750 | **5.0000** | **+0.6250** | **Perfect (5.0 / 5.0)** |
| **`multi_turn_trajectory_quality`** | 5.0000 | **5.0000** | 0.0000 | **Perfect (5.0 / 5.0)** |
| **`final_response_quality`** | 3.2500 | **4.7500** | **+1.5000** | **Outstanding Leap** |
| **`multi_turn_tool_use_quality`** | 5.0000 | 4.6250 | -0.3750 | Minor tool retry on epoxy |
| **`custom_response_quality`** | 5.0000 | 4.7500 | -0.2500 | High compliance |

---

## 2. Summary of Changes Between Runs

1. **Prompt Dataset Update (`basic-dataset.json`)**:
   - Expanded query prompts from asking solely for dimensions to explicitly demanding:
     - Room measurements & total square footage.
     - Required materials/supplies with standard waste buffer (+10%).
     - Estimated cost ranges.
   - Updated reference expected outputs to specify a concise, structured bulleted format.
2. **Evaluation Rubric Refinement (`eval_config.yaml`)**:
   - Replaced open-ended rating guidelines with an explicit 1–5 scale for `custom_response_quality` that penalizes missing supplies or absent cost estimates.
3. **Agent Instruction Alignment (`app/agent.py`)**:
   - Upgraded `detailed_instruction` with step-by-step requirements:
     - Invoke area calculation tools first.
     - Add 10% material buffer for cuts/waste.
     - Provide estimated market price brackets per material type.
     - Always end with a clean bulleted breakdown.
   - Switched agent default configuration to `PROMPT_STYLE = "detailed"`.

---

## 3. Recommendations for the Next Hill-Climbing Iteration

To drive mean scores across all metrics toward a consistent **>4.8 / 5.0**:

### 1. Isolate Evaluation Datasets (Purge Stale Traces)
- **Problem**: `agents-cli eval grade` picks up all legacy `.json` files in `artifacts/traces/`, diluting benchmark metrics with old `simple_instruction` failures.
- **Action**: Before running `agents-cli eval generate` and `eval grade`, archive or remove older traces from `artifacts/traces/` so grading evaluates only the current model version.

### 2. Supply Pricing Knowledge Lookup / Helper Tools
- **Problem**: `multi_turn_tool_use_quality` dipped slightly (4.625) because the agent occasionally retried or hesitated when calculating specialized flooring supplies (such as garage epoxy kits) using pure calculation tools.
- **Action**: Introduce a lightweight tool or structured lookup table for material unit costs and coverage rates (e.g. `get_material_coverage_and_cost(material_type, sqft)`) rather than asking the LLM to invent pricing heuristics.

### 3. Strict Template Output Enforcement
- **Problem**: On single runs, `custom_response_quality` scored a 4 instead of 5 if prose preamble preceded the bulleted breakdown.
- **Action**: Direct the system prompt with strict delimiter rules:
  ```text
  Format the final response strictly as:
  ### Measurements
  - Area: X sq ft
  ### Supplies & Materials (incl. 10% buffer)
  - [Item]: [Quantity] ([Unit Cost]) -> [Total Est.]
  ### Estimated Total
  - Total Cost: $[Low] - $[High]
  ```
