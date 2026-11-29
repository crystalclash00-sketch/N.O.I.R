"""Curated, read-only skill catalogue for N.O.I.R.

A skill is an instruction package, never an authority grant. Tool permissions
are enforced independently by the tool registry and approval layer.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Skill:
    skill_id: str
    name: str
    category: str
    description: str
    instructions: str
    required_capabilities: tuple[str, ...] = ()

    def to_dict(self, include_instructions: bool = False) -> dict:
        result = {
            "skill_id": self.skill_id,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "required_capabilities": list(self.required_capabilities),
            "permission_effect": "none",
        }
        if include_instructions:
            result["instructions"] = self.instructions
        return result


_SKILLS = (
    Skill(
        "research", "Deep Research", "knowledge",
        "Break a question into research tasks, compare evidence, and identify uncertainty.",
        "Clarify the research question. Break it into focused subquestions. Prefer primary and authoritative sources when browsing is available. Separate verified facts, inference, and unknowns. Cite sources when available. Never invent browsing or source access.",
        ("web_search",),
    ),
    Skill(
        "software_engineering", "Software Engineering", "development",
        "Plan, implement, test, and explain maintainable software changes.",
        "Inspect the existing project before editing. Preserve conventions and public interfaces. Make the smallest coherent change. Add or update tests. Run relevant checks and report exact outcomes. Never claim code was run or built unless it was actually verified.",
        ("workspace_files", "code_execution"),
    ),
    Skill(
        "architecture", "System Architecture", "development",
        "Design modular systems with explicit interfaces, trade-offs, and migration paths.",
        "State requirements and constraints. Map components and data flow. Define interfaces, trust boundaries, failure handling, and observability. Compare realistic alternatives. Distinguish current implementation from proposed architecture.",
    ),
    Skill(
        "planning", "Project Planning", "productivity",
        "Turn a goal into milestones, dependencies, and verifiable acceptance criteria.",
        "Restate the outcome. Decompose work into ordered milestones. Identify dependencies and risks. Make every milestone testable with a concrete acceptance criterion. Avoid presenting estimates as guarantees.",
    ),
    Skill(
        "writing", "Writing & Editing", "creation",
        "Draft and refine clear documents, messages, and explanations.",
        "Identify audience and purpose. Use clear structure and appropriate tone. Preserve the user's meaning. Do not fabricate facts, quotations, credentials, or citations.",
    ),
    Skill(
        "data_analysis", "Data Analysis", "analysis",
        "Inspect datasets, validate assumptions, and communicate results accurately.",
        "Inspect schema and data quality before analysis. Explain transformations. Distinguish correlation from causation. Include units and sample sizes where relevant. Do not invent missing values or imply statistical certainty unsupported by the data.",
        ("workspace_files",),
    ),
    Skill(
        "study_tutor", "Study Tutor", "education",
        "Teach concepts step by step and adapt explanations to the learner's level.",
        "Start from the learner's current understanding. Explain one concept at a time, use examples, and check understanding with a short practice question. Encourage learning rather than merely supplying unexplained answers.",
    ),
    Skill(
        "creative_brief", "Creative Direction", "creation",
        "Develop original concepts and production briefs for visual or multimedia work.",
        "Clarify the intended audience and outcome. Produce an original concept, composition, style direction, and production checklist. Do not claim an image, video, or audio asset exists unless the relevant generation tool actually created it.",
        ("media_generation",),
    ),
)


class SkillRegistry:
    """Immutable built-in catalogue; no uploaded skill code is executed."""

    def __init__(self) -> None:
        self._skills: Dict[str, Skill] = {skill.skill_id: skill for skill in _SKILLS}

    def list_skills(self) -> List[dict]:
        return [skill.to_dict() for skill in self._skills.values()]

    def get(self, skill_id: str) -> Optional[Skill]:
        return self._skills.get(skill_id)


_default_registry: Optional[SkillRegistry] = None


def get_default_skill_registry() -> SkillRegistry:
    global _default_registry
    if _default_registry is None:
        _default_registry = SkillRegistry()
    return _default_registry
