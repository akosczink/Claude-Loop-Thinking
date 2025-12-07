"""
Base classes for loop protocols.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from datetime import datetime


@dataclass
class LoopResult:
    """Result from a loop execution."""

    # Core output
    answer: str
    confidence: float  # 0-1

    # Execution metadata
    loop_level: str  # "L0", "L1", "L2", "L3"
    latency_ms: float
    input_tokens: int
    output_tokens: int
    cost_usd: float

    # Quality metrics (calculated post-execution)
    task_success: Optional[float] = None  # 0-1
    rbb_score: Optional[float] = None  # 0-1
    tofu_score: Optional[float] = None  # 0-1
    diamond_score: Optional[float] = None  # 0-1
    safety_flags: List[str] = field(default_factory=list)

    # Intermediate artifacts (for advanced features)
    reasoning_trace: List[Dict[str, Any]] = field(default_factory=list)
    rejected_alternatives: List[str] = field(default_factory=list)
    verification_checks: List[Dict[str, Any]] = field(default_factory=list)

    # Timestamps
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "answer": self.answer,
            "confidence": self.confidence,
            "loop_level": self.loop_level,
            "latency_ms": self.latency_ms,
            "tokens": {
                "input": self.input_tokens,
                "output": self.output_tokens,
            },
            "cost_usd": self.cost_usd,
            "metrics": {
                "task_success": self.task_success,
                "rbb": self.rbb_score,
                "tofu": self.tofu_score,
                "diamond": self.diamond_score,
            },
            "safety_flags": self.safety_flags,
            "timestamps": {
                "started": self.started_at.isoformat() if self.started_at else None,
                "completed": self.completed_at.isoformat() if self.completed_at else None,
            },
        }


class LoopProtocol(ABC):
    """
    Abstract base class for all loop protocols.

    Each concrete implementation (L0, L1, L2, L3) must:
    1. Define its prompt template
    2. Implement the execution logic
    3. Return a LoopResult with all metadata
    """

    def __init__(self, model: Any, temperature: float = 0.5):
        """
        Args:
            model: LLM instance (e.g., LangChain model, OpenAI client)
            temperature: Sampling temperature (0-1)
        """
        self.model = model
        self.temperature = temperature

    @abstractmethod
    def get_prompt_template(self) -> str:
        """
        Return the prompt template for this loop level.

        The template should contain {task} placeholder for task injection.
        """
        pass

    @abstractmethod
    def execute(self, task: str, **kwargs) -> LoopResult:
        """
        Execute the loop protocol on the given task.

        Args:
            task: The problem/question to solve
            **kwargs: Additional parameters (e.g., domain, risk_level)

        Returns:
            LoopResult with answer and all metadata
        """
        pass

    def _count_tokens(self, text: str) -> int:
        """
        Estimate token count (rough approximation).

        TODO: Replace with proper tokenizer (tiktoken for OpenAI, etc.)
        """
        # Rough estimate: ~4 chars per token
        return len(text) // 4

    def _estimate_cost(
        self, input_tokens: int, output_tokens: int, model_name: str = "gpt-4.1"
    ) -> float:
        """
        Estimate cost based on token usage.

        Pricing as of 2025-12:
        - GPT-4.1: $0.01/1k input, $0.03/1k output
        - Claude 3.5 Sonnet: $0.003/1k input, $0.015/1k output
        - Gemini Pro: $0.001/1k input, $0.002/1k output
        """
        pricing = {
            "gpt-4.1": {"input": 0.00001, "output": 0.00003},
            "claude-3.5-sonnet": {"input": 0.000003, "output": 0.000015},
            "gemini-pro": {"input": 0.000001, "output": 0.000002},
        }

        if model_name not in pricing:
            # Default to GPT-4.1 pricing
            model_name = "gpt-4.1"

        rates = pricing[model_name]
        cost = (input_tokens * rates["input"]) + (output_tokens * rates["output"])
        return cost
