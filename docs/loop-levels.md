# Loop Protocol Specifications (L0-L3)

## Overview

This document provides detailed prompt templates and execution specifications for each loop level. All templates are designed to be model-agnostic and minimize Tofu-generating motivational fluff.

## L0: Raw / One-Shot

### Characteristics
- Minimal instruction
- No structured reasoning
- No self-verification
- Fastest, lowest cost
- Baseline for all comparisons

### Prompt Template

```
TASK: {task_description}

INSTRUCTION: Answer the question directly and concisely in one response. Do not show intermediate steps or reasoning.

ANSWER:
```

### When to Use
- Simple factual queries
- Baseline comparison
- Time/cost-sensitive scenarios where accuracy isn't critical

### Expected Metrics
- **Latency**: 800-1200ms (p50)
- **Cost**: Baseline (1.0×)
- **Task Success**: 0.6-0.7 (varies by task)
- **Tofu**: 0.5-0.7 (moderate fluff)
- **Hallucination**: Moderate-High

---

## L1: Simple Chain-of-Thought (CoT)

### Characteristics
- Classic CoT prompting
- Implicit decomposition
- No explicit verification phase
- Good balance for routine tasks

### Prompt Template

```
TASK: {task_description}

INSTRUCTION: Think step-by-step and show your reasoning before providing your final answer.

Break down your thinking process, but do not use excessive motivational language or unnecessary elaboration.

RESPONSE:
```

### When to Use
- General reasoning tasks
- When decomposition helps but verification isn't critical
- Standard "thinking out loud" scenarios

### Expected Metrics
- **Latency**: 1000-1500ms (p50)
- **Cost**: 1.5× baseline
- **Task Success**: 0.75-0.85
- **Tofu**: 0.3-0.4 (reduced fluff due to focus on reasoning)
- **Hallucination**: Moderate

---

## L2: Decomposition + Verification

### Characteristics
- Explicit problem decomposition
- Dedicated verification phase
- **Cost-efficiency sweet spot**
- Recommended for most production tasks

### Prompt Template

```
TASK: {task_description}

PHASE 1: DECOMPOSITION
Break this problem into distinct, manageable subproblems. List them clearly.

PHASE 2: SOLUTION
Solve each subproblem in order. Show your work for each.

PHASE 3: VERIFICATION
For each subproblem solution:
- Check for logical consistency
- Verify against edge cases
- Identify any contradictions or weak points

PHASE 4: FINAL ANSWER
Based on verified subproblem solutions, provide your complete answer.

RESPONSE:
```

### When to Use
- Multi-step calculations
- Code generation/review
- Planning and breakdown tasks
- Any scenario where intermediate errors compound
- **Default for most production use cases**

### Expected Metrics
- **Latency**: 1800-2500ms (p50)
- **Cost**: 2.5× baseline
- **Task Success**: 0.90-0.95
- **Tofu**: 0.10-0.20 (low fluff, high signal)
- **Hallucination**: Low
- **ROI**: Excellent (best Task Success gain per extra cost)

---

## L3: Full Loop (Decomposition → Solve → Verify → Reflect → Refine)

### Characteristics
- Complete reasoning cycle
- Includes reflection and refinement
- Highest quality, highest cost
- For critical decisions and complex strategic tasks

### Prompt Template

```
TASK: {task_description}

PHASE 1: PLANNING & DECOMPOSITION
1. Analyze the problem structure
2. Break down into subproblems
3. Identify dependencies between subproblems
4. Note potential failure modes

PHASE 2: INITIAL SOLUTION
Solve each subproblem systematically. Document your reasoning.

PHASE 3: VERIFICATION
For each solution component:
- Check factual accuracy
- Test against edge cases
- Identify contradictions
- Verify logical consistency

PHASE 4: REFLECTION
Critically examine your solution:
- What assumptions did you make?
- Where is the reasoning weak or unclear?
- What alternative approaches exist?
- What are the risks of this solution?

PHASE 5: REFINEMENT
Based on your reflection:
- Strengthen weak areas
- Clarify ambiguities
- Address identified risks
- Consider alternative perspectives

PHASE 6: FINAL ANSWER
Provide your refined, verified solution with:
- Clear conclusion
- Confidence level (0-1)
- Key assumptions stated
- Known limitations/caveats

RESPONSE:
```

### When to Use
- High-stakes decisions
- Complex strategic planning
- High-risk domains (medical, legal, financial)
- Situations where error cost >> computation cost
- Research and analysis requiring deep rigor

### Expected Metrics
- **Latency**: 3500-5000ms (p50)
- **Cost**: 4-5× baseline
- **Task Success**: 0.95-0.98
- **Tofu**: 0.05-0.10 (minimal fluff, maximum density)
- **Hallucination**: Very Low
- **RBB**: 0.92-0.96 (high factual grounding)
- **Diamond Score**: Maximum (highest thought density)
- **ROI**: Poor on simple tasks, excellent on complex/strategic tasks

---

## Comparison Matrix

| Metric | L0 Raw | L1 CoT | L2 Decomp+Verify | L3 Full Loop |
|--------|--------|--------|------------------|--------------|
| **Latency (p50)** | 800ms | 1200ms | 2200ms | 4200ms |
| **Cost (relative)** | 1.0× | 1.5× | 2.5× | 4.5× |
| **Task Success** | 0.65 | 0.80 | 0.92 | 0.97 |
| **Tofu** | 0.60 | 0.35 | 0.15 | 0.08 |
| **RBB** | 0.55 | 0.70 | 0.90 | 0.95 |
| **Hallucination** | High | Moderate | Low | Very Low |
| **Best For** | Simple queries | General tasks | Most production | Critical decisions |

## Advanced: Loop Modulation Patterns

### Pattern 1: Difficulty-Adaptive Loop (DAL)

```python
def select_loop_level(task, model):
    perplexity = measure_uncertainty(task, model)

    if perplexity < 0.3:
        return L0  # Model is confident, no loop needed
    elif perplexity < 0.6:
        return L1  # Moderate uncertainty, simple CoT
    elif perplexity < 0.8:
        return L2  # Higher uncertainty, verification needed
    else:
        return L3  # High uncertainty, full loop required
```

### Pattern 2: Hybrid Loop (Fast Start + Deep Verification)

For user experience optimization:

1. **Immediate Response**: Return L0/L1 result to user instantly
2. **Background Verification**: Run L3 loop asynchronously
3. **Correction**: If L3 differs significantly, notify user of correction

### Pattern 3: Domain-Specific Loop Defaults

```python
LOOP_DEFAULTS = {
    "healthcare": L3,  # Always full loop for medical
    "legal": L3,       # Always full loop for legal
    "finance": L2,     # Verification required
    "general": L1,     # CoT sufficient
    "factual": L0,     # Raw lookup adequate
}
```

## Implementation Notes

### Contextual Inertia Management

When switching between loop levels mid-conversation:

⚠️ **Do NOT rapidly alternate** (e.g., L0 → L3 → L0 within same response)
✅ **DO include cooldown period** (min 2-3 exchanges between major shifts)
✅ **DO signal transitions** to user ("Switching to detailed analysis mode...")

### Stop Conditions

All loops should have explicit stop conditions to prevent:
- Infinite recursion in L3 Reflection phase
- Excessive token consumption

**Recommended Limits**:
- L2 Verification: Max 3 verification cycles
- L3 Reflection: Max 2 reflection iterations
- Total tokens: Hard cap at 4× input size

### Temperature Settings by Loop Level

```python
TEMPERATURE_BY_LEVEL = {
    "L0": 0.7,  # Slightly creative for natural output
    "L1": 0.5,  # Balanced reasoning
    "L2": 0.3,  # Focused verification
    "L3": 0.2,  # Rigorous, minimal randomness
}
```

---

## Experimental Loop Variants (Research Extensions)

### Dialectic Loop (Thesis-Antithesis-Synthesis)

```
1. Generate initial solution (Thesis)
2. Generate complete critique/opposite (Antithesis)
3. Synthesize balanced view
4. Repeat synthesis as new thesis (2-3 cycles)
```

**Use Case**: Strategy decisions, ethical dilemmas, trade-off analysis

### Paranoid Loop (3× Safety Verification)

```
1. Generate solution
2. Safety verification round 1
3. Safety verification round 2 (different angle)
4. Safety verification round 3 (adversarial)
```

**Use Case**: Red-teaming, security audit, compliance checking

**⚠️ Warning**: Safety bias accumulation — produces overly cautious outputs

### Dream-State Loop (Controlled Divergence)

```
1. Decompose problem
2. For each subproblem: Generate 5 creative alternatives
3. Verification filter (keep only feasible)
4. Synthesize best elements
```

**Use Case**: Innovation brainstorming, creative problem-solving

**⚠️ Warning**: Without verification, produces hallucinations

---

**Document Version**: v1.0
**Last Updated**: 2025-12-07
**Status**: Stable, ready for implementation
