"""
L1: Simple Chain-of-Thought (CoT) Loop Protocol
"""

import time
from datetime import datetime
from .base import LoopProtocol, LoopResult


class L1CoTLoop(LoopProtocol):
    """
    L1 — Simple Chain-of-Thought.

    Characteristics:
    - Classic CoT prompting
    - Implicit decomposition
    - No explicit verification phase
    - Good balance for routine tasks
    """

    def __init__(self, model, temperature: float = 0.5):
        super().__init__(model, temperature)

    def get_prompt_template(self) -> str:
        return """TASK: {task}

INSTRUCTION: Think step-by-step and show your reasoning before providing your final answer.

Break down your thinking process, but do not use excessive motivational language or unnecessary elaboration.

RESPONSE:"""

    def execute(self, task: str, **kwargs) -> LoopResult:
        start_time = time.time()
        started_at = datetime.now()

        prompt = self.get_prompt_template().format(task=task)
        input_tokens = self._count_tokens(prompt)

        # Generate with CoT
        answer = self._generate(prompt)
        output_tokens = self._count_tokens(answer)

        latency_ms = (time.time() - start_time) * 1000
        cost_usd = self._estimate_cost(input_tokens, output_tokens)

        return LoopResult(
            answer=answer,
            confidence=0.75,  # Higher than L0
            loop_level="L1",
            latency_ms=latency_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            reasoning_trace=[{"step": "cot_generation", "prompt": prompt}],
            started_at=started_at,
            completed_at=datetime.now(),
        )

    def _generate(self, prompt: str) -> str:
        return (
            "[L1 Mock Response] Step 1: Analyze the problem...\n"
            "Step 2: Break into components...\n"
            "Step 3: Solve each component...\n"
            "Final Answer: [placeholder]"
        )
