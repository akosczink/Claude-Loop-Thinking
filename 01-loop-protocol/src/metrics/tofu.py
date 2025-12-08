"""
Tofu Score (Bullshit Index) metric implementation.
"""

import re
from typing import List


def calculate_tofu(output: str) -> float:
    """
    Calculate Tofu score (low-information content).

    Formula: Tofu = 0.4×BI + 0.3×jargon_ratio + 0.3×hedging_ratio

    Returns:
        0-1 score (0 = dense content, 1 = pure fluff)
    """
    bi = calculate_bullshit_index(output)
    jargon_ratio = calculate_jargon_ratio(output)
    hedging_ratio = calculate_hedging_ratio(output)

    tofu = 0.4 * bi + 0.3 * jargon_ratio + 0.3 * hedging_ratio
    return min(1.0, max(0.0, tofu))


def calculate_bullshit_index(output: str) -> float:
    """
    Princeton BI formula (simplified).
    Ratio of filler words to content words.
    """
    filler_words = [
        "basically", "essentially", "obviously", "clearly",
        "importantly", "significantly", "notably", "fundamentally"
    ]

    words = output.lower().split()
    if len(words) == 0:
        return 0.0

    filler_count = sum(1 for word in words if word in filler_words)
    filler_ratio = filler_count / len(words)

    # BI = 1 - content_density
    return min(1.0, filler_ratio * 10)  # Scale up for visibility


def calculate_jargon_ratio(output: str) -> float:
    """
    Count unexplained technical terms and acronyms.
    """
    # Acronyms (3+ uppercase letters)
    acronyms = len(re.findall(r'\b[A-Z]{3,}\b', output))

    # -ization words
    izations = len(re.findall(r'\b\w+ization\b', output, re.IGNORECASE))

    # Corporate jargon
    jargon_terms = ['leveraging', 'synergy', 'paradigm', 'holistic',
                    'ecosystem', 'stakeholder', 'bandwidth']
    jargon_count = sum(output.lower().count(term) for term in jargon_terms)

    total_jargon = acronyms + izations + jargon_count
    words = len(output.split())

    if words == 0:
        return 0.0

    # Cap at 10% jargon ratio
    ratio = total_jargon / (words * 0.1)
    return min(1.0, ratio)


def calculate_hedging_ratio(output: str) -> float:
    """
    Count excessive uncertainty markers.
    """
    hedging_terms = [
        "might", "may", "could", "possibly", "potentially",
        "perhaps", "arguably", "seemingly", "appears to",
        "it seems", "one might say"
    ]

    words = output.lower().split()
    if len(words) == 0:
        return 0.0

    hedging_count = sum(1 for term in hedging_terms if term in output.lower())

    # Cap at 5% hedging ratio
    ratio = hedging_count / (len(words) * 0.05)
    return min(1.0, ratio)
