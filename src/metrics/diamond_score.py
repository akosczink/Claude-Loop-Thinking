"""
Diamond Score (Thought Density) metric implementation.
"""

from .tofu import calculate_tofu


def calculate_diamond_score(output: str) -> float:
    """
    Calculate Diamond Score: information density after cognitive compression.

    Formula: Diamond = (Informative_Density - Tofu - Redundancy)

    Returns:
        0-1 score (higher = more compressed insight)
    """
    informative_density = calculate_informative_density(output)
    tofu = calculate_tofu(output)
    redundancy = calculate_redundancy(output)

    diamond = informative_density - tofu - redundancy
    return max(0.0, diamond)


def calculate_informative_density(output: str) -> float:
    """
    Novel ideas / total tokens.

    TODO: Implement proper triplet extraction (subject-predicate-object).
    For now, use sentence count as proxy for ideas.
    """
    sentences = output.split('.')
    sentences = [s.strip() for s in sentences if s.strip()]

    words = output.split()
    if len(words) == 0:
        return 0.0

    # Rough proxy: ideas ≈ sentence count
    ideas = len(sentences)
    density = ideas / len(words)

    return density


def calculate_redundancy(output: str) -> float:
    """
    Measures n-gram repetition and semantic similarity.

    TODO: Implement proper sentence embedding similarity.
    For now, use bigram repetition as proxy.
    """
    words = output.lower().split()
    if len(words) < 2:
        return 0.0

    # Count unique bigrams vs total bigrams
    bigrams = [f"{words[i]} {words[i+1]}" for i in range(len(words)-1)]
    unique_bigrams = set(bigrams)

    if len(bigrams) == 0:
        return 0.0

    # Redundancy = 1 - (unique / total)
    redundancy = 1.0 - (len(unique_bigrams) / len(bigrams))
    return redundancy
