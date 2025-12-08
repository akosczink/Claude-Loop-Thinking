"""
Task Success Rate evaluation.
"""


def evaluate_task_success(output: str, ground_truth: str = None, task: str = None) -> float:
    """
    Evaluate task success rate.

    Args:
        output: Model's response
        ground_truth: Expected correct answer (if available)
        task: Original task description (for LLM-as-judge)

    Returns:
        0-1 score (0 = completely wrong, 1 = fully correct)
    """
    if ground_truth:
        return _evaluate_with_ground_truth(output, ground_truth)
    elif task:
        return _evaluate_with_llm_judge(output, task)
    else:
        # No evaluation possible
        return 0.5  # Neutral


def _evaluate_with_ground_truth(output: str, ground_truth: str) -> float:
    """
    Compare output to ground truth.

    TODO: Implement semantic similarity (embeddings).
    For now, simple substring matching.
    """
    output_lower = output.lower()
    truth_lower = ground_truth.lower()

    # Exact match
    if output_lower == truth_lower:
        return 1.0

    # Substring match
    if truth_lower in output_lower:
        return 0.8

    # Partial overlap (word-level)
    output_words = set(output_lower.split())
    truth_words = set(truth_lower.split())

    if len(truth_words) == 0:
        return 0.0

    overlap = len(output_words & truth_words) / len(truth_words)

    if overlap > 0.7:
        return 0.7
    elif overlap > 0.4:
        return 0.5
    else:
        return 0.2


def _evaluate_with_llm_judge(output: str, task: str) -> float:
    """
    Use LLM-as-judge for evaluation.

    TODO: Implement actual LLM judge call.
    For now, return placeholder score.
    """
    # Placeholder: length-based heuristic
    if len(output) > 100 and "answer" in output.lower():
        return 0.75
    else:
        return 0.5
