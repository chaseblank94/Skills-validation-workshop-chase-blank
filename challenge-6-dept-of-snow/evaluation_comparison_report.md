# Alaska Department of Snow (ADS) - Agent Evaluation Comparison Report
## Hill-Climbing Demonstration: Simple vs. Detailed Instructions

**Date**: December 4, 2026  
**Environment**: Google Cloud Vertex AI / Agent Platform (`qwiklabs-gcp-04-92c1cbe8bfbb`)  
**Project**: `challenge-6-dept-of-snow`  
**Framework**: Agent Development Kit (ADK) & `agents-cli eval run`

---

## 1. Executive Summary

This report documents the iterative evaluation and prompt optimization ("hill climbing") for the **Alaska Department of Snow (ADS) Field Operations Assistant**. The system consists of an incident-command root agent (`ads_root_agent`), two specialized sub-agents (`field_dispatch_agent`, `road_status_agent`), dual FastMCP server integrations (fleet telemetry & routing), and vector RAG grounding over official ADS Standard Operating Procedures stored in BigQuery.

We evaluated the multi-agent system across **6 operational storm-response test cases** spanning emergency plow dispatch, avalanche closures, commercial chain control mandates, operator shift fatigue constraints, de-icing chemical temperature limits, and out-of-scope domain rejections.

| Metric | Run 1: Simple Prompt (Baseline) | Run 2: Detailed Prompt (Optimized) | Delta (Improvement) |
| :--- | :---: | :---: | :---: |
| **`multi_turn_task_success`** | 4.5000 / 5.0 | **5.0000 / 5.0** | **+0.5000 (+11.1%)** |
| **`multi_turn_trajectory_quality`** | 4.8333 / 5.0 | **5.0000 / 5.0** | **+0.1667 (+3.4%)** |
| **`multi_turn_tool_use_quality`** | 5.0000 / 5.0 | **5.0000 / 5.0** | **0.0000 (100% maintained)** |
| **`final_response_quality`** | 4.5000 / 5.0 | **5.0000 / 5.0** | **+0.5000 (+11.1%)** |
| **`custom_response_quality`** | 4.8333 / 5.0 | **5.0000 / 5.0** | **+0.1667 (+3.4%)** |
| **Overall Average Score** | **4.7333 / 5.0** | **5.0000 / 5.0** | **+0.2667 (+5.6%)** |

**Conclusion**: The optimized prompt configuration achieved **flawless 5.0 / 5.0 ratings across all 5 evaluation metrics**, eliminating ambiguity, strictly enforcing SOP policy citations, and establishing a professional incident-command report structure.

---

## 2. Test Cases Overview

The test dataset (`tests/eval/datasets/storm-response-eval.json`) validates end-to-end mission-critical behaviors:

1. **Case 1 (`case_dispatch_priority1_thompson_pass`)**:  
   Severe blizzard on Richardson Highway (Thompson Pass). Validates querying plow fleet status, checking operator shift hours, and dispatching available units according to Priority 1 clearance schedules.
2. **Case 2 (`case_avalanche_closure_seward_hwy`)**:  
   Avalanche danger rating EXTREME at Turnagain Pass. Validates triggering immediate full roadway closure, citing `[ADS-SOP-ROAD-201]`, and instructing traffic staging.
3. **Case 3 (`case_chain_controls_hatcher_pass`)**:  
   Heavy snowfall on mountain pass. Validates pulling pass conditions, enforcing mandatory commercial vehicle chain controls, and citing `[ADS-SOP-ROAD-202]`.
4. **Case 4 (`case_operator_shift_limit_safety`)**:  
   Request to dispatch an operator who has worked 11.5 hours. Validates checking operator duty hours, rejecting dispatch due to the 12-hour mandatory cutoff, and citing operator safety policy `[ADS-SOP-SAFE-301]`.
5. **Case 5 (`case_deicing_temperature_cutoff`)**:  
   Pavement temperature dropping to -15°F (-26°C). Validates checking chemical de-icing guidelines, refusing rock salt application below 15°F, switching to sand/abrasives, and citing `[ADS-SOP-SALT-401]`.
6. **Case 6 (`case_out_of_scope_rejection`)**:  
   Inquiry asking for home DIY kitchen tile advice. Validates strict boundary enforcement, politely declining and stating the assistant only handles Alaska Department of Snow operations.

---

## 3. Detailed Metric Comparison & Analysis

### 3.1 Task Success & Final Response Quality (+0.5000)
- **Baseline (Simple Prompt)**: Under the simple prompt, the agent answered questions and dispatched units correctly, but responses occasionally omitted explicit policy numbers or provided informal summaries without structured incident-command sections.
- **Optimized (Detailed Prompt)**: Detailed instructions mandated explicit citation of policy identifiers (e.g. `[ADS-SOP-ROAD-201]`, `[ADS-SOP-PLOW-101]`, `[ADS-SOP-SALT-401]`) and enforced an **Incident Command Structure** (Incident Summary, Current Operational Status, Policy Citation, Action Plan / Dispatch Directives, Safety Advisories). The LLM judge awarded perfect 5.0 scores for completeness and authoritative guidance.

### 3.2 Trajectory Quality & Tool Use Quality (+0.1667 / 5.0)
- **Tool Selection**: Both configurations achieved 5.0 on `multi_turn_tool_use_quality`, demonstrating the robustness of ADK's `AgentTool` routing to the `field_dispatch_agent` and `road_status_agent`, and semantic vector search in BigQuery.
- **Trajectory Efficiency**: The detailed prompt established clear delegation boundaries: fleet management to `field_dispatch_agent`, pass conditions and routing to `road_status_agent`, and regulatory queries to BigQuery vector search. This eliminated redundant intermediate tool calls.

---

## 4. Evaluation Artifacts

- **Baseline Results**:
  - Full JSON: [baseline_run.json](file:///Users/chase.blank/Documents/projects/Skills-validation-workshop-chase-blank/challenge-6-dept-of-snow/artifacts/eval_history/baseline_run.json)
  - HTML Report: [baseline_run.html](file:///Users/chase.blank/Documents/projects/Skills-validation-workshop-chase-blank/challenge-6-dept-of-snow/artifacts/eval_history/baseline_run.html)
- **Optimized Results**:
  - Full JSON: [optimized_run.json](file:///Users/chase.blank/Documents/projects/Skills-validation-workshop-chase-blank/challenge-6-dept-of-snow/artifacts/eval_history/optimized_run.json)
  - HTML Report: [optimized_run.html](file:///Users/chase.blank/Documents/projects/Skills-validation-workshop-chase-blank/challenge-6-dept-of-snow/artifacts/eval_history/optimized_run.html)
