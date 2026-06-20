from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.config import load_config
from src.persona_detector import Persona
from src.rag import RetrievalResult


@dataclass
class EscalationDecision:
    should_escalate: bool
    reasons: list[str] = field(default_factory=list)


@dataclass
class HandoffSummary:
    persona: str
    issue: str
    conversation_history: list[dict[str, str]]
    documents_used: list[str]
    attempted_steps: list[str]
    recommendation: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "persona": self.persona,
            "issue": self.issue,
            "conversation_history": self.conversation_history,
            "documents_used": self.documents_used,
            "attempted_steps": self.attempted_steps,
            "recommendation": self.recommendation,
        }


class EscalationManager:
    def __init__(self):
        self.config = load_config()["escalation"]
        self.unsatisfied_turns = 0
        self.attempted_steps: list[str] = []

    def record_attempt(self, step: str) -> None:
        if step and step not in self.attempted_steps:
            self.attempted_steps.append(step)

    def record_satisfaction(self, satisfied: bool) -> None:
        if satisfied:
            self.unsatisfied_turns = 0
        else:
            self.unsatisfied_turns += 1

    def check_escalation(
        self,
        message: str,
        retrieval: RetrievalResult,
        explicit_escalation_request: bool = False,
    ) -> EscalationDecision:
        reasons: list[str] = []

        if explicit_escalation_request:
            reasons.append("User explicitly requested human support")

        if self.config.get("escalate_on_no_results") and not retrieval.has_results:
            reasons.append("No relevant information found in knowledge base")

        if self.config.get("escalate_on_low_confidence"):
            min_score = self.config.get("min_retrieval_score", 0.35)
            if retrieval.has_results and retrieval.max_score < min_score:
                reasons.append(
                    f"Low retrieval confidence ({retrieval.max_score:.2f} < {min_score})"
                )

        max_turns = self.config.get("max_unsatisfied_turns", 2)
        if self.unsatisfied_turns >= max_turns:
            reasons.append(
                f"User remains dissatisfied after {self.unsatisfied_turns} interactions"
            )

        if self.config.get("escalate_on_sensitive_topics"):
            lower = message.lower()
            for keyword in self.config.get("sensitive_keywords", []):
                if keyword.lower() in lower:
                    reasons.append(f"Sensitive topic detected: '{keyword}'")
                    break

        return EscalationDecision(should_escalate=len(reasons) > 0, reasons=reasons)

    def build_handoff(
        self,
        persona: Persona,
        issue: str,
        conversation_history: list[dict[str, str]],
        documents_used: list[str],
        recommendation: str,
    ) -> HandoffSummary:
        return HandoffSummary(
            persona=persona.value,
            issue=issue,
            conversation_history=conversation_history,
            documents_used=documents_used,
            attempted_steps=list(self.attempted_steps),
            recommendation=recommendation,
        )
