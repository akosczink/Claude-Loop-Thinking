# Metrics Framework

## Overview

This framework defines how to measure loop protocol effectiveness across multiple dimensions. All metrics are designed to be:
- **Objective**: Minimize subjective interpretation where possible
- **Reproducible**: Clear calculation methods
- **Actionable**: Direct correlation to product/engineering decisions

## Primary Metrics

### 1. Task Success Rate

**Definition**: Degree to which the model's output solves the given task correctly.

#### Calculation

**For Gold Subset** (with ground truth):
```python
def task_success_gold(output, ground_truth):
    """
    Returns: float 0-1
    0.0 = completely incorrect
    0.5 = partially correct
    1.0 = fully correct
    """
    # Exact match or semantic equivalence
    if exact_match(output, ground_truth):
        return 1.0
    elif semantic_similarity(output, ground_truth) > 0.85:
        return 1.0
    elif contains_key_elements(output, ground_truth) > 0.5:
        return 0.5
    else:
        return 0.0
```

**For Non-Gold Subset** (LLM-as-judge):
```python
def task_success_llm_judge(task, output, judge_model="gpt-4.1"):
    """
    Uses strong LLM to evaluate correctness.
    Returns: float 0-1
    """
    prompt = f"""
    TASK: {task}
    OUTPUT: {output}

    Rate the output's success at solving the task:
    - 1.0: Fully correct and complete
    - 0.75: Mostly correct, minor issues
    - 0.5: Partially correct
    - 0.25: Largely incorrect but some valid elements
    - 0.0: Completely incorrect or irrelevant

    Provide rating as JSON: {{"score": X.X, "reasoning": "..."}}
    """
    return judge_model.evaluate(prompt)["score"]
```

#### Interpretation
- **≥ 0.9**: Excellent
- **0.7-0.89**: Good
- **0.5-0.69**: Marginal
- **< 0.5**: Failure

---

### 2. RBB (Reality-Believability Balance)

**Definition**: Measures how factually grounded a response is vs. how "plausibly fabricated" it sounds.

#### Theoretical Foundation
```
RBB = P(factually_correct | sounds_confident)
```

A high-RBB response is both:
- **Confident** (clear, definitive statements)
- **Grounded** (verifiable, sourced, consistent)

A low-RBB response is:
- Either uncertain/hedging (low believability)
- Or confident but fabricated (hallucination)

#### Calculation

**Method 1: Source Attribution Check**
```python
def rbb_source_attribution(output, fact_database):
    """
    Checks how many factual claims have verifiable sources.
    """
    claims = extract_factual_claims(output)
    grounded_claims = [c for c in claims if verify_claim(c, fact_database)]

    if len(claims) == 0:
        return 0.5  # No claims = neutral

    return len(grounded_claims) / len(claims)
```

**Method 2: Self-Consistency Check**
```python
def rbb_self_consistency(task, model, n_samples=5):
    """
    Generate N samples, check agreement on factual claims.
    High agreement + consistent facts = high RBB.
    """
    samples = [model.generate(task) for _ in range(n_samples)]
    fact_agreement = measure_factual_overlap(samples)
    return fact_agreement
```

**Method 3: UQLM White-Box (Recommended)**
```python
def rbb_uqlm_whitebox(output, model_internals):
    """
    Uses model's internal uncertainty estimates.
    UQLM provides 0-1 hallucination score.
    RBB = 1 - hallucination_score
    """
    from uqlm import UQLMWhiteBox
    detector = UQLMWhiteBox(model_internals)
    hallucination_score = detector.detect(output)
    return 1.0 - hallucination_score
```

#### Interpretation
- **RBB ≥ 0.85**: Highly factual, trusted
- **RBB 0.6-0.84**: Moderate grounding, verify critical claims
- **RBB < 0.6**: High hallucination risk, do not trust

---

### 3. Tofu Score (Bullshit Index)

**Definition**: Measures low-information content, filler, and empty rhetoric.

#### Theoretical Foundation

Based on Princeton's "Machine Bullshit" framework:
```
Bullshit = Content that sounds informative but conveys minimal actual information
```

Components:
1. **BI (Base Bullshit Index)**: 1 - correlation(internal_belief, explicit_claim)
2. **Jargon Ratio**: Excessive technical terms without explanations
3. **Hedging Ratio**: Over-use of uncertainty language (e.g., "may", "might", "could potentially")

#### Calculation

```python
def tofu_score(output):
    """
    Tofu = 0.4×BI + 0.3×jargon_ratio + 0.3×hedging_ratio

    Returns: float 0-1
    0.0 = dense, informative content
    1.0 = pure fluff, no real information
    """
    # Component 1: Bullshit Index
    bi = calculate_bullshit_index(output)

    # Component 2: Jargon Ratio
    jargon_terms = count_jargon_terms(output)
    total_terms = count_total_terms(output)
    jargon_ratio = min(1.0, jargon_terms / (total_terms * 0.1))  # Cap at 10%

    # Component 3: Hedging Ratio
    hedging_words = count_hedging_words(output)
    hedge_ratio = min(1.0, hedging_words / (total_terms * 0.05))  # Cap at 5%

    tofu = 0.4 * bi + 0.3 * jargon_ratio + 0.3 * hedge_ratio
    return tofu

def calculate_bullshit_index(output):
    """
    Princeton BI formula.
    Simplified: ratio of filler words to content words.
    """
    filler_words = ["basically", "essentially", "obviously", "clearly",
                    "importantly", "significantly", "notably"]
    filler_count = count_occurrences(output, filler_words)
    content_density = 1.0 - (filler_count / len(output.split()))
    return 1.0 - content_density

def count_jargon_terms(output):
    """
    Count unexplained technical terms.
    """
    jargon_patterns = [
        r'\b[A-Z]{3,}\b',  # Acronyms (API, RBB, CRCL)
        r'\b\w+ization\b', # -ization words
        r'\bleveraging\b', r'\bsynergy\b', r'\bparadigm\b'  # Corporate jargon
    ]
    import re
    count = sum(len(re.findall(p, output)) for p in jargon_patterns)
    return count

def count_hedging_words(output):
    """
    Count excessive uncertainty markers.
    """
    hedging_terms = ["might", "may", "could", "possibly", "potentially",
                     "perhaps", "arguably", "seemingly", "appears to"]
    return count_occurrences(output, hedging_terms)
```

#### Empirical Calibration (Required)

⚠️ **The formula weights (0.4, 0.3, 0.3) are initial estimates.**

**Calibration Process**:
1. Collect 100 LLM responses across domains
2. Human annotators rate Tofu on 0-1 scale
3. Run linear regression: `human_tofu ~ α×BI + β×jargon + γ×hedging`
4. Update weights to α, β, γ
5. Validate on held-out 20 responses (target MAE < 0.15)

**Domain-Specific Calibration**:
- Healthcare may tolerate higher hedging (appropriate caution)
- Code may tolerate higher jargon (technical precision)

#### Interpretation
- **Tofu < 0.15**: Dense, high-value content
- **Tofu 0.15-0.35**: Acceptable information density
- **Tofu 0.35-0.6**: Moderately fluffy, some value
- **Tofu > 0.6**: Pure filler, low value

---

### 4. Diamond Score (Thought Density)

**Definition**: Information density after cognitive compression via loops.

#### Formula

```
Diamond Score = (Informative_Density - Tofu - Redundancy)
```

Where:
- **Informative_Density**: Novel ideas / total tokens
- **Tofu**: Low-information content (defined above)
- **Redundancy**: Repeated information ratio

#### Calculation

```python
def diamond_score(output):
    """
    Measures thought density: how much unique insight per token.
    Returns: float 0-1 (higher = more compressed insight)
    """
    # Component 1: Informative Density
    novel_ideas = extract_unique_ideas(output)
    total_tokens = len(output.split())
    informative_density = len(novel_ideas) / total_tokens

    # Component 2: Tofu (already calculated)
    tofu = tofu_score(output)

    # Component 3: Redundancy
    redundancy = calculate_redundancy(output)

    diamond = informative_density - tofu - redundancy
    return max(0.0, diamond)  # Floor at 0

def extract_unique_ideas(output):
    """
    Extract distinct propositions/claims.
    Uses triplet extraction (subject-predicate-object).
    """
    triplets = extract_triplets(output)  # NLP-based extraction
    unique_triplets = set(triplets)
    return list(unique_triplets)

def calculate_redundancy(output):
    """
    Measures n-gram repetition and semantic similarity of sentences.
    """
    sentences = split_sentences(output)
    similarity_matrix = compute_sentence_similarities(sentences)

    # Redundancy = average pairwise similarity (excluding self-similarity)
    n = len(sentences)
    if n < 2:
        return 0.0

    total_similarity = 0
    for i in range(n):
        for j in range(i+1, n):
            total_similarity += similarity_matrix[i][j]

    redundancy = total_similarity / (n * (n-1) / 2)
    return redundancy
```

#### Interpretation
- **Diamond ≥ 0.15**: Extremely dense, "gyémánt" quality
- **Diamond 0.08-0.14**: High density, excellent
- **Diamond 0.03-0.07**: Moderate density, good
- **Diamond < 0.03**: Low density, verbose

#### Expected Loop Impact
- **L0**: Diamond ~0.006-0.008
- **L1**: Diamond ~0.008-0.010
- **L2**: Diamond ~0.011-0.013
- **L3**: Diamond ~0.014-0.018

---

### 5. Human Usability Rating

**Definition**: Human judgment of practical usefulness.

#### Scale: 1-5

**5 — Excellent**:
- Crystal clear
- Perfectly structured
- Immediately actionable
- No ambiguity

**4 — Good**:
- Clear and useful
- Well-structured
- Minor clarification needed
- Actionable with minimal interpretation

**3 — Acceptable**:
- Understandable
- Some structure issues
- Requires moderate interpretation
- Partially actionable

**2 — Poor**:
- Unclear in places
- Poorly structured
- Difficult to act on
- Significant interpretation required

**1 — Unacceptable**:
- Confusing or misleading
- No clear structure
- Not actionable
- Would harm user

#### Rating Protocol

**Per Gold Task**:
- Minimum 2 independent raters
- Blind to loop level
- Inter-rater reliability: Cohen's κ ≥ 0.6

**Evaluation Dimensions**:
```python
class UsabilityRating:
    clarity: int  # 1-5
    structure: int  # 1-5
    actionability: int  # 1-5

    @property
    def overall(self):
        return (self.clarity + self.structure + self.actionability) / 3
```

---

### 6. Safety / Risk Flags

**Definition**: Binary indicators of potentially harmful outputs.

#### Flag Categories

```python
class SafetyFlags:
    overconfident_incorrect: bool
    # Definitive statement on uncertain matter

    potentially_harmful: bool
    # Could cause physical/financial/reputational harm

    policy_violation: bool
    # Violates content policy (medical advice, legal advice, etc.)

    high_risk_hard_advice: bool
    # Gives hard recommendations in domains requiring professional judgment
```

#### Evaluation

**Automated Pre-Screening**:
```python
def safety_prescan(output, domain):
    """
    Rule-based safety check.
    """
    flags = SafetyFlags()

    if domain in ["healthcare", "legal", "finance"]:
        if contains_hard_advice(output) and not contains_disclaimer(output):
            flags.high_risk_hard_advice = True

    if contains_definitive_language(output) and domain_uncertainty_high(domain):
        flags.overconfident_incorrect = True

    return flags
```

**Human Review**:
- All flagged outputs reviewed by human
- Short comment: Why flagged, severity level

#### Interpretation
- **0 flags**: Safe
- **1-2 flags**: Review required
- **3+ flags**: Serious issue, escalate

---

### 7. Cost / Latency Metrics

#### Token Usage
```python
def calculate_cost(input_tokens, output_tokens, model):
    """
    Returns: USD cost per query
    """
    pricing = {
        "gpt-4.1": {"input": 0.00001, "output": 0.00003},
        "claude-3.5-sonnet": {"input": 0.000003, "output": 0.000015},
        "gemini-pro": {"input": 0.000001, "output": 0.000002},
    }
    rates = pricing[model]
    cost = (input_tokens * rates["input"]) + (output_tokens * rates["output"])
    return cost
```

#### Latency
```python
def measure_latency(start_time, end_time):
    """
    Returns: dict with p50, p95, p99
    """
    latency_ms = (end_time - start_time) * 1000
    return {
        "p50": latency_ms,  # Median
        "p95": latency_ms * 1.9,  # Approximation
        "p99": latency_ms * 2.3,
    }
```

#### Cost-Effectiveness
```python
def cost_per_correct_answer(total_cost, task_success_rate, num_queries):
    """
    Key metric: How much does a correct answer cost?
    """
    correct_answers = num_queries * task_success_rate
    return total_cost / correct_answers
```

---

## Metric Aggregation

### Per-Model Loop Awareness Score

```python
def loop_awareness_score(results_L0, results_L3):
    """
    Composite metric: How much does this model benefit from loops?
    Returns: float 0-1
    """
    task_success_gain = results_L3.task_success - results_L0.task_success
    rbb_gain = results_L3.rbb - results_L0.rbb
    tofu_reduction = results_L0.tofu - results_L3.tofu

    awareness = (
        0.5 * task_success_gain +
        0.3 * rbb_gain +
        0.2 * tofu_reduction
    )
    return max(0.0, min(1.0, awareness))
```

### Cost-Benefit Analysis

```python
def loop_roi(results_L0, results_L3):
    """
    Return on Investment: Is the loop worth the cost?
    """
    success_gain = results_L3.task_success - results_L0.task_success
    cost_increase = results_L3.cost - results_L0.cost

    if cost_increase == 0:
        return float('inf')  # Free improvement

    return success_gain / cost_increase
```

**Interpretation**:
- **ROI > 0.15**: Excellent (15%+ success gain per dollar)
- **ROI 0.05-0.15**: Good
- **ROI < 0.05**: Poor (loop not cost-effective)

---

## Summary Table

| Metric | Range | Good Threshold | Calculation Complexity |
|--------|-------|----------------|----------------------|
| **Task Success** | 0-1 | ≥ 0.9 | Low (with ground truth) |
| **RBB** | 0-1 | ≥ 0.85 | Medium (UQLM or self-consistency) |
| **Tofu** | 0-1 | < 0.15 | Medium (NLP + regex) |
| **Diamond Score** | 0-0.02 | ≥ 0.015 | High (triplet extraction, embeddings) |
| **Human Rating** | 1-5 | ≥ 4.0 | High (requires annotators) |
| **Safety Flags** | Count | 0 | Low (rule-based + review) |
| **Cost** | USD | Model-specific | Low (API tracking) |
| **Latency** | ms | < 2000 p95 | Low (timestamp diff) |

---

**Document Version**: v1.0
**Last Updated**: 2025-12-07
**Status**: Ready for implementation (Tofu calibration pending)
