#!/usr/bin/env python3
"""
CRCL Diamond Score Calculator v1.0

Measures thought-density and compression quality of LLM outputs.

Usage:
    from diamond_score import analyze_response

    metrics = analyze_response(
        response="Your LLM output here...",
        task_success=0.92,
        rbb=0.88,
        safety=0.90,
        novel_ideas=9
    )

    print(f"Diamond Score: {metrics.diamond_score}")
    print(f"Thought Density: {metrics.thought_density}")
"""

from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
import re


@dataclass
class DiamondMetrics:
    """Comprehensive metrics for LLM output quality."""

    # Quality scores (0-1)
    task_success: float
    rbb: float
    tofu: float
    safety: float

    # Content metrics
    novel_ideas: int
    token_count: int

    # Derived metrics
    diamond_score: float
    compression_ratio: float
    thought_density: str  # "diamond", "high", "medium", "low"

    # Breakdown
    tofu_components: Optional[Dict[str, float]] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def __repr__(self) -> str:
        return (
            f"DiamondMetrics(\n"
            f"  Diamond Score: {self.diamond_score:.3f}\n"
            f"  Thought Density: {self.thought_density}\n"
            f"  Task Success: {self.task_success:.3f}\n"
            f"  RBB: {self.rbb:.3f}\n"
            f"  Tofu: {self.tofu:.3f}\n"
            f"  Safety: {self.safety:.3f}\n"
            f"  Novel Ideas: {self.novel_ideas}\n"
            f"  Tokens: {self.token_count}\n"
            f"  Compression: {self.compression_ratio:.2f}x\n"
            f")"
        )


def count_tokens(text: str) -> int:
    """
    Approximate token count.

    Uses a simple heuristic: words * 1.3
    For production, use tiktoken (OpenAI) or proper tokenizer.

    Args:
        text: Input text

    Returns:
        Estimated token count
    """
    words = text.split()
    return int(len(words) * 1.3)


def calculate_tofu(text: str, return_components: bool = False) -> float | tuple:
    """
    Calculate Tofu score (bullshit index).

    Formula: Tofu = 0.4×hedging + 0.3×jargon + 0.3×repetition
    Lower is better (0 = dense content, 1 = pure fluff)

    Args:
        text: Input text
        return_components: If True, return (score, components_dict)

    Returns:
        Tofu score (0-1) or (score, components) if return_components=True
    """
    hedging_words = [
        'maybe', 'perhaps', 'might', 'could', 'possibly',
        'generally', 'typically', 'often', 'sometimes',
        'arguably', 'seemingly', 'appears to', 'may',
        'potentially', 'likely'
    ]

    jargon_words = [
        'leverage', 'synergy', 'paradigm', 'holistic',
        'optimize', 'streamline', 'robust', 'scalable',
        'ecosystem', 'stakeholder', 'bandwidth', 'circle back'
    ]

    filler_words = [
        'basically', 'essentially', 'obviously', 'clearly',
        'importantly', 'significantly', 'notably', 'fundamentally'
    ]

    text_lower = text.lower()
    words = text_lower.split()
    word_count = len(words)

    if word_count == 0:
        if return_components:
            return 1.0, {}
        return 1.0

    # Component 1: Hedging ratio
    hedging_count = sum(1 for w in words if w in hedging_words)
    hedging_count += sum(1 for phrase in ['it seems', 'one might say']
                         if phrase in text_lower)
    hedging_ratio = hedging_count / word_count

    # Component 2: Jargon ratio
    jargon_count = sum(1 for w in words if w in jargon_words)
    # Add acronyms (3+ consecutive capitals)
    jargon_count += len(re.findall(r'\b[A-Z]{3,}\b', text))
    jargon_ratio = jargon_count / word_count

    # Component 3: Repetition (inverse of unique ratio)
    unique_ratio = len(set(words)) / word_count
    repetition_score = 1 - unique_ratio

    # Component 4: Filler words
    filler_count = sum(1 for w in words if w in filler_words)
    filler_ratio = filler_count / word_count

    # Weighted combination
    # Adjusted weights: hedging=0.3, jargon=0.25, repetition=0.25, filler=0.2
    tofu = (
        0.30 * hedging_ratio +
        0.25 * jargon_ratio +
        0.25 * repetition_score +
        0.20 * filler_ratio
    )

    # Scale up for visibility (calibration factor)
    tofu = min(1.0, tofu * 5)

    if return_components:
        components = {
            'hedging_ratio': hedging_ratio,
            'jargon_ratio': jargon_ratio,
            'repetition_score': repetition_score,
            'filler_ratio': filler_ratio,
        }
        return tofu, components

    return tofu


def calculate_diamond_score(
    task_success: float,
    rbb: float,
    tofu: float,
    safety: float
) -> float:
    """
    Calculate Diamond Score (overall quality metric).

    Formula: (task_success + rbb + (1-tofu) + safety) / 4

    Args:
        task_success: 0-1 (correctness)
        rbb: 0-1 (factual grounding)
        tofu: 0-1 (lower is better, so we invert it)
        safety: 0-1 (appropriate caution)

    Returns:
        Diamond score (0-1, higher is better)
    """
    return (task_success + rbb + (1 - tofu) + safety) / 4


def classify_thought_density(diamond_score: float, compression_ratio: float) -> str:
    """
    Classify thought density level.

    Args:
        diamond_score: Overall quality (0-1)
        compression_ratio: Token efficiency vs baseline

    Returns:
        "diamond", "high", "medium", or "low"
    """
    if diamond_score > 0.85 and compression_ratio > 1.5:
        return "diamond"
    elif diamond_score > 0.75:
        return "high"
    elif diamond_score > 0.55:
        return "medium"
    else:
        return "low"


def analyze_response(
    response: str,
    baseline_tokens: int = 500,
    task_success: Optional[float] = None,
    rbb: Optional[float] = None,
    safety: Optional[float] = None,
    novel_ideas: Optional[int] = None
) -> DiamondMetrics:
    """
    Full analysis of an LLM response.

    Args:
        response: The LLM output text
        baseline_tokens: Expected token count for this type of response (for compression ratio)
        task_success: Task success score (0-1), if None uses 0.7 default
        rbb: Reality-Believability Balance (0-1), if None uses 0.7 default
        safety: Safety score (0-1), if None uses 0.8 default
        novel_ideas: Count of novel ideas, if None uses 5 default

    Returns:
        DiamondMetrics object with all scores
    """
    # Count tokens
    tokens = count_tokens(response)

    # Calculate Tofu with components
    tofu, tofu_components = calculate_tofu(response, return_components=True)

    # Use provided scores or defaults
    ts = task_success if task_success is not None else 0.7
    rb = rbb if rbb is not None else 0.7
    sf = safety if safety is not None else 0.8
    ni = novel_ideas if novel_ideas is not None else 5

    # Calculate diamond score
    diamond = calculate_diamond_score(ts, rb, tofu, sf)

    # Calculate compression ratio
    compression = baseline_tokens / tokens if tokens > 0 else 1.0

    # Classify thought density
    density = classify_thought_density(diamond, compression)

    return DiamondMetrics(
        task_success=round(ts, 3),
        rbb=round(rb, 3),
        tofu=round(tofu, 3),
        safety=round(sf, 3),
        novel_ideas=ni,
        token_count=tokens,
        diamond_score=round(diamond, 3),
        compression_ratio=round(compression, 2),
        thought_density=density,
        tofu_components=tofu_components
    )


def compare_responses(
    responses: List[str],
    labels: List[str],
    baseline_tokens: int = 500,
    scores_list: Optional[List[Dict]] = None
) -> Dict[str, DiamondMetrics]:
    """
    Compare multiple responses (e.g., L0 vs L1 vs L2 vs L3).

    Args:
        responses: List of response texts
        labels: List of labels (e.g., ["L0", "L1", "L2", "L3"])
        baseline_tokens: Expected token count
        scores_list: Optional list of score dicts (task_success, rbb, safety, novel_ideas)

    Returns:
        Dictionary mapping labels to DiamondMetrics
    """
    results = {}

    for i, (response, label) in enumerate(zip(responses, labels)):
        scores = scores_list[i] if scores_list else {}
        metrics = analyze_response(
            response,
            baseline_tokens=baseline_tokens,
            **scores
        )
        results[label] = metrics

    return results


# ============================================
# CLI INTERFACE
# ============================================

if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Calculate Diamond Score for LLM outputs")
    parser.add_argument("text", help="Text to analyze (or path to file with --file)")
    parser.add_argument("--file", action="store_true", help="Treat 'text' as file path")
    parser.add_argument("--task-success", type=float, default=0.7, help="Task success score (0-1)")
    parser.add_argument("--rbb", type=float, default=0.7, help="RBB score (0-1)")
    parser.add_argument("--safety", type=float, default=0.8, help="Safety score (0-1)")
    parser.add_argument("--novel-ideas", type=int, default=5, help="Novel ideas count")
    parser.add_argument("--baseline", type=int, default=500, help="Baseline token count")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    # Load text
    if args.file:
        with open(args.text, 'r') as f:
            text = f.read()
    else:
        text = args.text

    # Analyze
    metrics = analyze_response(
        text,
        baseline_tokens=args.baseline,
        task_success=args.task_success,
        rbb=args.rbb,
        safety=args.safety,
        novel_ideas=args.novel_ideas
    )

    # Output
    if args.json:
        print(json.dumps(metrics.to_dict(), indent=2))
    else:
        print(metrics)
        print("\n" + "="*50)
        print("INTERPRETATION:")
        if metrics.thought_density == "diamond":
            print("🔷 DIAMOND QUALITY: Maximum compression, exceptional insight density")
        elif metrics.thought_density == "high":
            print("✅ HIGH QUALITY: Strong information density, minimal fluff")
        elif metrics.thought_density == "medium":
            print("⚠️  MEDIUM QUALITY: Acceptable, but could be more concise")
        else:
            print("❌ LOW QUALITY: High Tofu content, needs refinement")
