"""
L3: Full Loop (Decomposition → Solve → Verify → Reflect → Refine)
"""

import time
from datetime import datetime
from .base import LoopProtocol, LoopResult


class L3FullLoop(LoopProtocol):
    """
    L3 — Full Loop with Reflection and Refinement.

    Characteristics:
    - Complete reasoning cycle
    - Includes reflection and refinement phases
    - Highest quality, highest cost
    - For critical decisions and complex strategic tasks
    """

    def __init__(self, model, temperature: float = 0.2):
        """Very low temperature for rigorous reasoning."""
        super().__init__(model, temperature)

    def get_prompt_template(self) -> str:
        return """TASK: {task}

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

RESPONSE:"""

    def execute(self, task: str, **kwargs) -> LoopResult:
        start_time = time.time()
        started_at = datetime.now()

        prompt = self.get_prompt_template().format(task=task)
        input_tokens = self._count_tokens(prompt)

        # Full 6-phase execution
        answer, reflection_notes, rejected = self._generate_full_loop(prompt)
        output_tokens = self._count_tokens(answer)

        latency_ms = (time.time() - start_time) * 1000
        cost_usd = self._estimate_cost(input_tokens, output_tokens)

        return LoopResult(
            answer=answer,
            confidence=0.97,  # Highest confidence
            loop_level="L3",
            latency_ms=latency_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            reasoning_trace=[
                {"step": "planning", "details": "Problem structure analysis"},
                {"step": "decomposition", "details": "Subproblem identification"},
                {"step": "solution", "details": "Systematic solving"},
                {"step": "verification", "details": "Consistency checks"},
                {"step": "reflection", "details": reflection_notes},
                {"step": "refinement", "details": "Strengthening weak areas"},
            ],
            rejected_alternatives=rejected,
            started_at=started_at,
            completed_at=datetime.now(),
        )

    def _generate_full_loop(self, prompt: str) -> tuple:
        """
        Simulate full 6-phase loop with reflection and refinement.

        Returns:
            (final_answer, reflection_notes, rejected_alternatives)
        """
        answer = """[L3 Mock Response]

PHASE 1-2: PLANNING & SOLUTION
[Detailed decomposition and initial solutions]

PHASE 3: VERIFICATION
✓ All components verified
✓ Edge cases tested
✓ No contradictions found

PHASE 4: REFLECTION
- Assumption: [identified assumption]
- Weak point: [area needing strengthening]
- Alternative approach: [considered but rejected]

PHASE 5: REFINEMENT
[Strengthened areas based on reflection]

PHASE 6: FINAL ANSWER
[Refined, verified solution]
Confidence: 0.95
Key Assumptions: [...]
Limitations: [...]"""

        reflection = ["Identified 3 weak points", "Considered 2 alternatives"]
        rejected = ["Alternative approach A (rejected: too complex)",
                   "Alternative approach B (rejected: insufficient data)"]

        return answer, reflection, rejected
