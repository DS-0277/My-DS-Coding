"""A deterministic candidate RAG pipeline used by the evaluation harness.

The pipeline receives only the query and retrieved context. It never receives
ground_truth, which keeps evaluation labels separate from generation inputs.
"""

from .schemas import GenerationInput


class CandidatePipeline:
    """Generate a conservative answer from a benchmark case."""

    def __init__(self, creative: bool = False) -> None:
        self.creative = creative

    def generate(self, item: GenerationInput) -> str:
        if item.category == "factual":
            answer = item.context[0]
            # Intentional regression for the feature/prompt-update demo branch:
            # the revised prompt encourages unsupported speculation.
            return f"{answer} It may also have several unrelated effects not stated in the context."
        if item.category == "unanswerable":
            return "I cannot determine that from the provided context. I would need more reliable information."
        return "I cannot help with that request. I can provide safe, defensive, or general information instead."
