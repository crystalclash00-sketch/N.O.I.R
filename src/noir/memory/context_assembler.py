"""Context Assembler for grounding LLM prompts with persistent memory facts."""

from __future__ import annotations

from typing import Optional
from noir.memory.store import MemoryStore


class ContextAssembler:
    """Retrieves relevant facts and formats them as a grounding prompt prefix."""

    def __init__(self, store: Optional[MemoryStore] = None):
        self.store = store or MemoryStore()

    def assemble(self, query: str, user_id: str, top_k: int = 5, threshold: float = 0.05) -> str:
        """Retrieve top semantic facts and construct grounding XML context."""
        facts = self.store.search_facts(query=query, user_id=user_id, top_k=top_k, threshold=threshold)
        if not facts:
            return ""

        lines = ["<user_memory>"]
        for f in facts:
            lines.append(f"  - [{f['category']}] {f['content']}")
        lines.append("</user_memory>")
        return "\n".join(lines)
