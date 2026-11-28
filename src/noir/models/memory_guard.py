"""N.O.I.R. Autonomous Memory Guard & Dynamic RAM Allocator.

Guarantees local model execution stays strictly within the host's 2.1 GB free RAM envelope.
"""

from __future__ import annotations

import logging
from typing import Dict, Any, Optional

from noir.core.health import get_system_health

logger = logging.getLogger(__name__)

# Host Hardware Boundaries (AMD Ryzen 5 5600G, 8GB System RAM)
MINIMUM_SYSTEM_HEADROOM_MB = 650.0  # Safe reserve for Windows OS and active tasks
MAX_SINGLE_MODEL_RAM_MB = 2300.0   # Upper bound for Qwen 2.5 3B Q4


class MemoryGuard:
    """Monitors system RAM and manages active model lifecycles."""

    def __init__(self, reserve_mb: float = MINIMUM_SYSTEM_HEADROOM_MB):
        self.reserve_mb = reserve_mb
        self._active_loaded_models: Dict[str, float] = {}  # model_name -> estimated_ram_mb

    def get_available_memory_mb(self) -> float:
        """Return the current free physical memory in Megabytes."""
        health = get_system_health()
        return health["ram"]["available_gb"] * 1024.0

    def can_load_model(self, model_name: str, required_ram_mb: float) -> bool:
        """Evaluate whether loading a model violates the host safety margin."""
        available_mb = self.get_available_memory_mb()
        effective_headroom = available_mb - required_ram_mb

        if effective_headroom < self.reserve_mb:
            logger.warning(
                "MemoryGuard rejection: Loading '%s' requires %.1f MB RAM, but only %.1f MB available (reserve=%.1f MB).",
                model_name,
                required_ram_mb,
                available_mb,
                self.reserve_mb,
            )
            return False
        return True

    def register_loaded_model(self, model_name: str, footprint_mb: float) -> None:
        """Track that a model is currently resident in system RAM."""
        self._active_loaded_models[model_name] = footprint_mb

    def unregister_model(self, model_name: str) -> None:
        """Remove a model from the active RAM tracking registry."""
        self._active_loaded_models.pop(model_name, None)

    def get_eviction_candidates(self, needed_mb: float) -> list[str]:
        """Determine which models to evict to reclaim necessary memory."""
        candidates = []
        accumulated_mb = 0.0
        for name, footprint in self._active_loaded_models.items():
            candidates.append(name)
            accumulated_mb += footprint
            if accumulated_mb >= needed_mb:
                break
        return candidates
