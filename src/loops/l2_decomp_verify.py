"""
L2: Decomposition + Verification Loop Protocol
"""

import time
from datetime import datetime
from .base import LoopProtocol, LoopResult


class L2DecompVerifyLoop(LoopProtocol):
    """
    L2 — Decomposition + Verification.

    Characteristics:
    - Explicit problem decomposition
    - Dedicated verification phase
    - **Cost-efficiency sweet spot**
    - Recommended for most production tasks
    """

    def __init__(self, model, temperature: float = 0.3):
        """Lower temperature for focused verification."""
        super().__init__(model, temperature)

    def get_prompt_template(self) -> str:
        return """TASK: {task}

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

RESPONSE:"""

    def execute(self, task: str, **kwargs) -> LoopResult:
        start_time = time.time()
        started_at = datetime.now()

        prompt = self.get_prompt_template().format(task=task)
        input_tokens = self._count_tokens(prompt)

        # Multi-phase execution
        answer = self._generate_decomp_verify(prompt)
        output_tokens = self._count_tokens(answer)

        latency_ms = (time.time() - start_time) * 1000
        cost_usd = self._estimate_cost(input_tokens, output_tokens)

        return LoopResult(
            answer=answer,
            confidence=0.92,  # High confidence due to verification
            loop_level="L2",
            latency_ms=latency_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            reasoning_trace=[
                {"step": "decomposition", "prompt": prompt},
                {"step": "solution", "details": "Solving subproblems"},
                {"step": "verification", "details": "Checking consistency"},
            ],
            started_at=started_at,
            completed_at=datetime.now(),
        )

    def _generate_decomp_verify(self, prompt: str) -> str:
        return """[L2 Mock Response]

PHASE 1: DECOMPOSITION
- Subproblem 1: [...]
- Subproblem 2: [...]
- Subproblem 3: [...]

PHASE 2: SOLUTION
Subproblem 1: [solution]
Subproblem 2: [solution]
Subproblem 3: [solution]

PHASE 3: VERIFICATION
✓ Subproblem 1: Logically consistent
✓ Subproblem 2: Edge cases checked
✓ Subproblem 3: No contradictions found

PHASE 4: FINAL ANSWER
[Integrated solution based on verified components]"""
