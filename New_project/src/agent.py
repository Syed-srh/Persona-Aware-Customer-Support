from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from src.escalation import EscalationManager, HandoffSummary
from src.persona_detector import PersonaResult, detect_persona
from src.rag import KnowledgeBase, RetrievalResult
from src.response_generator import generate_response


@dataclass
class AgentResponse:
    user_message: str
    persona: PersonaResult
    retrieval: RetrievalResult
    response: str
    escalated: bool
    escalation_reasons: list[str] = field(default_factory=list)
    handoff_summary: HandoffSummary | None = None
    sources: list[dict[str, Any]] = field(default_factory=list)

    def to_display_dict(self) -> dict[str, Any]:
        return {
            "user_message": self.user_message,
            "detected_persona": self.persona.persona.value,
            "persona_confidence": self.persona.confidence,
            "persona_signals": self.persona.signals,
            "retrieved_sources": self.sources,
            "response": self.response,
            "escalated": self.escalated,
            "escalation_reasons": self.escalation_reasons,
            "handoff_summary": self.handoff_summary.to_dict() if self.handoff_summary else None,
        }


class SupportAgent:
    def __init__(self, knowledge_base: KnowledgeBase | None = None):
        self.kb = knowledge_base or KnowledgeBase()
        self.escalation = EscalationManager()
        self.conversation_history: list[dict[str, str]] = []
        self.current_issue: str = ""

    def process_message(self, message: str) -> AgentResponse:
        if not self.current_issue:
            self.current_issue = message

        user_messages = [t["content"] for t in self.conversation_history if t["role"] == "user"]
        persona = detect_persona(message, user_messages)

        retrieval = self.kb.retrieve(message)
        sources = [
            {
                "source": c.source,
                "section": c.section,
                "page": c.page,
                "score": c.score,
                "preview": c.content[:120] + "..." if len(c.content) > 120 else c.content,
            }
            for c in retrieval.chunks
        ]

        explicit_escalation = any(
            phrase in message.lower()
            for phrase in ("speak to human", "talk to human", "human agent", "real person", "escalate")
        )

        escalation_decision = self.escalation.check_escalation(
            message, retrieval, explicit_escalation
        )

        if escalation_decision.should_escalate:
            handoff = self.escalation.build_handoff(
                persona=persona.persona,
                issue=self.current_issue,
                conversation_history=list(self.conversation_history),
                documents_used=list({c.source for c in retrieval.chunks}),
                recommendation=self._recommendation(persona, retrieval, escalation_decision.reasons),
            )
            response_text = self._escalation_message(handoff)
            result = AgentResponse(
                user_message=message,
                persona=persona,
                retrieval=retrieval,
                response=response_text,
                escalated=True,
                escalation_reasons=escalation_decision.reasons,
                handoff_summary=handoff,
                sources=sources,
            )
        else:
            response_text = generate_response(persona.persona, message, retrieval.chunks)
            self.escalation.record_attempt(
                f"Provided guidance from: {', '.join({c.source for c in retrieval.chunks}) or 'none'}"
            )
            result = AgentResponse(
                user_message=message,
                persona=persona,
                retrieval=retrieval,
                response=response_text,
                escalated=False,
                sources=sources,
            )

        self.conversation_history.append({"role": "user", "content": message})
        self.conversation_history.append({"role": "assistant", "content": result.response})
        return result

    def record_feedback(self, satisfied: bool) -> None:
        self.escalation.record_satisfaction(satisfied)

    def reset(self) -> None:
        self.conversation_history.clear()
        self.current_issue = ""
        self.escalation = EscalationManager()

    @staticmethod
    def _recommendation(persona: PersonaResult, retrieval: RetrievalResult, reasons: list[str]) -> str:
        if not retrieval.has_results:
            return "Manual investigation required — no matching documentation found"
        if "Sensitive topic" in " ".join(reasons):
            return "Route to specialized team (billing/legal/account security)"
        if persona.persona.value == "Technical Expert":
            return "Engineering review — check server logs and API gateway metrics"
        if persona.persona.value == "Business Executive":
            return "Account manager follow-up with SLA timeline and business impact assessment"
        return "Investigate account status and verify recent system changes"

    @staticmethod
    def _escalation_message(handoff: HandoffSummary) -> str:
        return (
            "I'm connecting you with a human support specialist who can assist further.\n\n"
            "A structured handoff summary has been prepared for the support team. "
            f"They will have context on your issue: \"{handoff.issue[:100]}...\"\n\n"
            f"Recommended next step: {handoff.recommendation}"
        )

    def handoff_json(self, handoff: HandoffSummary) -> str:
        return json.dumps(handoff.to_dict(), indent=2)
