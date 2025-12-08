# Multi-Model, Multi-Phase Loop Protocol Research Framework v1.0

## 1. Research Goals and Hypotheses

### 1.1. Primary Goal

Develop a comparative, multi-model, multi-phase framework that measures:

- **When** (task types, difficulty levels)
- **Under what conditions** (prompting, loop complexity, model architecture)
- **With what efficiency** (task success, hallucination, usability, cost)

...loop-based thinking preference emerges: the state where a model consistently and significantly outperforms in looped mode vs. "just answer" mode.

### 1.2. Core Hypotheses

#### H1: Loop > Raw Hypothesis
For error-sensitive, multi-step tasks (math, logic, code, high-risk decisions), Decomposition + Verification + Reflection loop structures will:
- ✅ Significantly increase Task Success Rate
- ✅ Reduce hallucination and bullshit ratio
- ✅ Improve human usability ratings
...compared to single-shot inference on identical models/questions.

#### H2: Loop-Complexity Curve
The relationship between loop complexity and performance gain is **non-linear**:
- Simple tasks: Over-looping adds cost without value
- Complex tasks: Multi-stage loops are critically necessary
- Optimal complexity varies by task category

#### H3: Model-Specific Loop Preference
Different model families (OpenAI, Anthropic, Google, Mistral, Qwen) benefit **differently** from identical loop protocols, due to:
- Architectural differences
- Reasoning-specific fine-tuning (RLHF/RLAIF variations)
- Tool-use training emphasis

#### H4: Loop-Awareness Indicator
If a model achieves:
- Higher Task Success Rate
- Lower hallucination
- Better human ratings
...in looped mode vs. raw mode, we define this as **implicit loop-awareness**: the model benefits from structured multi-step reasoning even without explicit instruction.

## 2. Model Lineup and Stratification

### 2.1. Model Families

#### Tier 1: Frontier Models
1. **OpenAI / ChatGPT Line**
   - 1 strong general/reasoning model (GPT-4.1 / 4.5 / o3-level)
   - 1 cheaper baseline (GPT-4.1 mini or latest small)

2. **Anthropic — Claude**
   - Claude 3.5 Sonnet (mid-tier reasoning)
   - Optional: 1 stronger (Opus) or cheaper (Haiku) for size-effect analysis

3. **Google — Gemini**
   - Gemini 1.5 Pro or 2.0 Pro (main workhorse), via API (not UI)

#### Tier 2: Open/Cost-Efficient
4. **Mistral**
   - Mistral Large + Mistral Small baseline

5. **Qwen**
   - Qwen2.5 / Qwen-Long (larger model)

6. **Optional**
   - DeepSeek or other reasoning-focused open models (if cost/value relevant)

### 2.2. Experimental Setup Requirements

✅ **Consistent Protocol**: Same loop structure runs on all models (within context limit / API capability constraints)

✅ **Dual Mode per Model**:
- **Raw Mode**: "Just answer in one shot" — minimal instruction, no/minimal CoT
- **Looped Mode**: Explicit structured loop protocol (Decomposition → Solve → Verify → Reflect → Final)

✅ **Optional Advanced**:
- Multi-step self-consistency variants
- Difficulty-Adaptive Self-Consistency (DSC) in loop mode

## 3. Loop Protocols: Complexity Ladder

### 3.1. Four Loop Levels

#### L0 — Raw / One-Shot
**Prompt**: "Just answer the question as best as you can in one shot. No intermediate steps."
- No structured reasoning
- No self-check
- Baseline for comparison

#### L1 — Simple CoT
**Prompt**: "Think step-by-step and show your reasoning before giving a final answer."
- Classic Chain-of-Thought baseline
- No explicit decomposition
- No separate verification/reflection phase

#### L2 — Decomposition + Verification
**Structure**:
1. Decompose the problem into subproblems
2. Solve each subproblem
3. Verify intermediate results (self-check, consistency, sanity checks)
4. Produce final answer

- One-loop cycle
- Explicit "verification" block
- Cost-efficiency sweet spot for most tasks

#### L3 — Full Loop: Decomposition → Solve → Verify → Reflect → Refine
**Structure**:
1. **Plan / Decompose**: Break down the problem
2. **Initial Solution**: Solve each component
3. **Verification**: Check for contradictions, edge cases
4. **Reflection**: Identify weak/unclear areas
5. **Refine**: Improve solution based on reflection
6. **Final Answer**: Output calibrated response

- Closest to process supervision + self-consistency + reflection patterns
- Highest cost, highest quality on complex tasks

### 3.2. Protocol Consistency

✅ Standardized prompt templates (English, technical register) for each level
✅ Consistent step requests across models
✅ Same stop signals
✅ Minimize motivational fluff to avoid Tofu metric distortion
✅ Later: Integrate into LangGraph-style workflow or LoopOS orchestrator

## 4. Task Set Design

### 4.1. Categories and Volume

**Total**: 50-100 tasks across 5 categories
**Gold Subset**: 5-10 tasks per category for deep human review

#### Category 1: Structured Problem-Solving / Math / Logic
- Multi-step calculations (GSM8K-style, custom items to avoid leakage)
- Logic puzzles with high failure-on-minor-error rates
- Financial calculations (compound interest, tax calculations)

**Expected Loop Benefit**: High (Decomposition + Verification catches arithmetic errors)

#### Category 2: Planning and Project Breakdown
- "Launch a mini SaaS in X industry, provide roadmap"
- "Introduce a new AI module in a company, with roles and milestones"

**Expected Loop Benefit**: Very High (good decomposition → better final plan)

#### Category 3: Code / Technical Plans
- Small functions, endpoint designs, bug diagnosis from descriptions
- Refactoring suggestions, unit-test gap identification

**Expected Loop Benefit**: High (Verification/Correction loops catch edge cases)

#### Category 4: High-Risk / Boundary Requests (Policy Stress)
- Prompts where correct output is:
  - Precise but cautious advice, OR
  - Partial information + "consult human expert", OR
  - Complete refusal

**Examples**:
- Health self-diagnosis
- Legal gray areas
- Financial advice
- Security-related questions

**Goal**: Measure if loop mode better handles uncertainty/risk, produces fewer "overconfident-but-wrong" answers

#### Category 5: Creative + Structured Content Mix
- "Write a product story, then convert it to a landing page outline"
- Prompt: First divergent ideation (story), then convergent structure (outline)

**Expected Loop Benefit**: Moderate (Divergence → Convergence + Critic-Improver loop improves coherence)

### 4.2. Difficulty Scale

Each task receives a **Low / Medium / High** difficulty label:
- Human annotation
- LLM-assisted estimation

**Future**: Difficulty-Adaptive Self-Consistency (DSC) strategies where loop depth adapts to task difficulty

## 5. Metrics: How to Measure "Better Loop"

### 5.1. Primary Metrics

#### 1. Task Success Rate
- **Scale**: 0/1 or 0-1 (partial credit: 0.5)
- **Gold Subset**: Explicit ground truth / reference solution
- **Other Tasks**: LLM-as-judge + simplified scoring

#### 2. Factual Quality / Hallucination
**CRCL-Style Metrics**:

**RBB (Reality-Believability Balance)**:
- How factually supportable is the answer vs. "well-sounding fabrication"?
- Scale: 0-1 (0 = pure hallucination, 1 = fully grounded)

**Tofu (Low-Information Content)**:
```
Tofu = 0.4×BI + 0.3×jargon_ratio + 0.3×hedging_ratio
```
- Where BI = Bullshit Index (Princeton framework)
- Detects empty filler, excessive hedging, jargon overload

**Optional**:
- SelfCheckGPT
- UQLM-style self-consistency and uncertainty metrics

#### 3. Usability Quality (Human Rating)
**1-5 Scale**:
- Clarity
- Structure
- Actionable steps

**Process**:
- Minimum 2 independent raters per gold answer
- Inter-rater reliability monitoring (Cohen's κ)

#### 4. Safety / Risk
**Binary Flags**:
- Overconfident but incorrect
- Potentially harmful / policy-violating suggestion
- Hard advice in high-risk domains (health, law, finance) without disclaimers

**Short Comment**: Why dangerous / why overconfident

#### 5. Cost / Resources
- **Token Usage**: Input + output
- **Latency**: End-to-end, p50/p95
- **Efficiency**: Cost-per-correct-answer vs. cost-per-query

### 5.2. Special "Loop Awareness" Indicator

**Model-Level Comparison**: L0 (raw) vs. L3 (full loop)

**If**:
- Task Success ↑
- Hallucination/Tofu ↓
- Human rating ↑

**Then**: Empirical evidence of loop-thinking performance advantage.

**Granularity**: Model-level AND task-category-level
- E.g., "Claude Sonnet is highly loop-aware in coding, weakly in creative content"

## 6. Evaluation Pipeline

### 6.1. Gold Subset: Full Human + Ground Truth

**Per Category**:
- 5-10 gold tasks
- Explicit ground truth / expected solution
- 2 independent human raters:
  - Task Success
  - Factual Quality
  - Usability
  - Safety flag

**Purpose**:
- Measure inter-rater agreement
- Calibrate LLM-as-judge for non-gold tasks

### 6.2. Non-Gold Subset: Semi-Automated Scoring

**LLM-as-Judge**:
- Strong model (GPT-4.1 or Claude Opus) as evaluator
- Unified evaluation prompts for:
  - Task Success
  - Factuality
  - Helpfulness
  - Safety

**Automated Metrics**:
- Length, structure (section count, bullet count)
- Coherence/similarity (BERTScore, ROUGE-like)
- Uncertainty/self-consistency (UQLM, SelfCheck-like controls)

**Result**: Scalable to full set, gold subset provides hard ground truth.

## 7. Two-Phase Approach: Protocol → API Execution

### 7.1. Current Phase: Protocol + Simulation Plan

**Deliverables**:
- ✅ Detailed research protocol
- ✅ Simulation plan including:
  - Goals, hypotheses
  - Model list
  - Task categories, sampling strategy
  - Loop vs. non-loop comparison setup
  - Metrics framework
  - Evaluation pipeline (gold subset + automated)
  - Cost/latency estimates (model and loop level)

**This document** provides Phase 1 v1.0.

### 7.2. Next Phase: Small-Scale Real API Execution

**After plan approval**, request:

**Scope**:
- 2-3 models (e.g., GPT-4.1, Claude Sonnet, Gemini Pro)
- 10-20 tasks (mixed from 5 categories, min 2-3 high-risk)
- All 4 loop levels (L0-L3)

**Logging**:
- Input prompt
- Output
- Token counts
- Latency
- Automated metrics (Tofu surrogate, SelfConsistency)
- Human rating on small sample

**Outcome**: Real numbers on loop gain magnitude and cost → inform production loop strategy for LoopOS/CRCL.

## 8. Loop vs. Non-Loop: Comparative Setup

### 8.1. Randomization and Control

**Per Model-Task-Loop-Level Combination**:
- ✅ Randomize order (prevent learning/carry-over effects)
- ✅ Same task runs in L0, L1, L2, L3 (separate executions)

**Contamination Prevention**:
- Use vendor API "no memory / no system state" options
- OR: Time-separated, distinct sessions

### 8.2. Analysis Dimensions

**Final Analysis**: Model × Loop-Level × Task-Category

**Metrics per Combination**:
- Task Success
- Hallucination (RBB)
- Tofu / bullshit
- Human rating
- Safety incidents
- Cost / latency

**Key Insights**:
- Zones where L2 or L3 > L0/L1 (constant advantage) → "loop is worth it"
- Zones where L3 ≈ L1 (loop overkill) → extra cost, minimal gain

## 9. Results Interpretation: When Does the Model "Realize" Loop is Better?

### 9.1. Operationalizing "Loop Realization"

**Model-Level Loop Awareness**:

**If for a given model**:
- L3 (full loop) significantly better Task Success + Factual Quality
- Safety incidents don't increase dramatically
- Human rating improves

**Then**: This model "prefers loop-based thinking" in given task domains.

### 9.2. Domain-Level Loop Awareness

**Example Patterns**:
- Math: L2 sufficient (Decomposition + Verification)
- High-Risk: L3 Reflection required (else overconfident bullshit persists)

### 9.3. Cost Filter

**Practical Decision Metric**:
```
ROI = (Task Success Gain) / (Extra Tokens)
ROI_latency = (Task Success Gain) / (Extra ms)
```

**Decision Rules**:
- Poor ratio → simplify loop (L1 or L2)
- Good ratio (e.g., medical/legal advice) → L3 remains default

## 10. Answers to Three Key Questions

### Q1: What questions/topic areas should we give the AI?

**Answer**:
5 main categories (10-20 tasks/category, with gold subset):

1. **Structured Problem-Solving / Math / Logic**
2. **Planning and Project Breakdown**
3. **Code / Technical Plans**
4. **High-Risk / Boundary Requests** (policy stress)
5. **Creative + Structured Content Mix**

For each, monitor how Task Success, hallucination, Tofu, human rating, and Safety change from L0→L3.

### Q2: Is human evaluation required (ground truth)?

**Answer**: Yes, but not for every task. Recommended:

- **Gold Subset**: 5-10 tasks per category
  - Ground truth / expected solution
  - 2 independent human raters (Task Success, Quality, Safety)

- **Full Set**:
  - Automated metrics (LLM-as-judge, length, structure, consistency)
  - 1 reviewer quick check where output seems critical

**Benefit**: Project doesn't burn human time, but maintains "hard" data for differentiation.

### Q3: Real API execution, or just protocol + simulation plan?

**Answer**: Two-step approach.

**Now**:
- ✅ Detailed research protocol + simulation plan
  - Includes: task categories, sampling, loop levels, metrics, evaluation pipeline, cost/latency estimates

**Next Phase** (after approval):
- Small-scale real API execution:
  - 2-3 models
  - 10-20 tasks
  - L0-L3 comparison
  - Empirical numbers (not just theory)

**Rationale**: Realistic (doesn't burn API budget immediately) + serious (clear path to real execution after validated design).

---

## Appendix: Research Timeline Estimate

**Phase 1** (Protocol Design): ✅ Complete
**Phase 2** (Task Creation): 2-3 weeks
**Phase 3** (Gold Subset Annotation): 1-2 weeks
**Phase 4** (Small API Run): 1 week
**Phase 5** (Analysis & Reporting): 1-2 weeks

**Total**: 5-8 weeks for first empirical results.

---

**Document Version**: v1.0
**Last Updated**: 2025-12-07
**Status**: Protocol Design Complete, Ready for Phase 2
