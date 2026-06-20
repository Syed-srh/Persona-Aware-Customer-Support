from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum


class Persona(str, Enum):
    TECHNICAL_EXPERT = "Technical Expert"
    FRUSTRATED_USER = "Frustrated User"
    BUSINESS_EXECUTIVE = "Business Executive"


@dataclass
class PersonaResult:
    persona: Persona
    confidence: float
    signals: list[str]


TECHNICAL_PATTERNS = [
    (r"\bapi\b", "mentions API"),
    (r"\bendpoint\b", "mentions endpoint"),
    (r"\bauthentication\b|\bauth\b", "mentions authentication"),
    (r"\blog(s)?\b", "requests logs"),
    (r"\bconfig(uration)?\b", "mentions configuration"),
    (r"\berror\s*(code|message|details?)\b", "asks for error details"),
    (r"\bssl\b|\btls\b|\boauth\b|\bjwt\b|\bwebhook\b", "uses technical terms"),
    (r"\bdebug(ging)?\b", "mentions debugging"),
    (r"\bstack\s*trace\b", "mentions stack trace"),
    (r"\bhttp\s*\d{3}\b", "references HTTP status"),
    (r"\broot\s*cause\b", "asks for root cause"),
    (r"\bjson\b|\bxml\b|\brest\b|\bgraphql\b", "uses protocol/format terms"),
]

FRUSTRATED_PATTERNS = [
    (r"!{2,}", "multiple exclamation marks"),
    (r"\b(frustrated|annoyed|angry|furious)\b", "expresses frustration"),
    (r"\b(nothing\s+works|doesn'?t\s+work|still\s+not\s+working)\b", "reports failure"),
    (r"\b(tried\s+everything|waste\s+of\s+time)\b", "expresses exhaustion"),
    (r"\b(urgent|asap|immediately|right\s+now)\b", "urgent language"),
    (r"\b(ridiculous|unacceptable|terrible|awful)\b", "negative sentiment"),
    (r"\b(again|still|yet\s+again)\b", "repeated complaint"),
    (r"\bhelp\s*me\b.*\b(please|now)\b", "pleading tone"),
    (r"\bthis\s+is\s+(broken|useless)\b", "strong negative"),
]

EXECUTIVE_PATTERNS = [
    (r"\b(business\s+impact|operational\s+impact)\b", "asks about business impact"),
    (r"\b(when\s+will|timeline|eta|resolution\s+time)\b", "asks for timeline"),
    (r"\b(cost|revenue|downtime|productivity)\b", "business metrics"),
    (r"\b(executive|leadership|stakeholder|board)\b", "executive context"),
    (r"\b(sla|service\s+level)\b", "SLA focus"),
    (r"\b(summary|brief|concise|bottom\s+line)\b", "wants brevity"),
    (r"\bimpact.*(operations|business|team)\b", "impact focus"),
    (r"\bhow\s+does\s+this\s+affect\b", "outcome focus"),
    (r"\b(priority|escalat(e|ion))\b", "priority language"),
]


def _score_patterns(text: str, patterns: list[tuple[str, str]]) -> tuple[float, list[str]]:
    lower = text.lower()
    signals: list[str] = []
    score = 0.0
    for pattern, signal in patterns:
        if re.search(pattern, lower, re.IGNORECASE):
            score += 1.0
            signals.append(signal)
    return score, signals


def detect_persona(message: str, conversation_history: list[str] | None = None) -> PersonaResult:
    """Classify customer persona from message and optional history."""
    combined = message
    if conversation_history:
        combined = " ".join(conversation_history[-3:] + [message])

    tech_score, tech_signals = _score_patterns(combined, TECHNICAL_PATTERNS)
    frustrated_score, frustrated_signals = _score_patterns(combined, FRUSTRATED_PATTERNS)
    exec_score, exec_signals = _score_patterns(combined, EXECUTIVE_PATTERNS)

    scores = {
        Persona.TECHNICAL_EXPERT: tech_score,
        Persona.FRUSTRATED_USER: frustrated_score,
        Persona.BUSINESS_EXECUTIVE: exec_score,
    }
    signal_map = {
        Persona.TECHNICAL_EXPERT: tech_signals,
        Persona.FRUSTRATED_USER: frustrated_signals,
        Persona.BUSINESS_EXECUTIVE: exec_signals,
    }

    max_score = max(scores.values())
    if max_score == 0:
        return PersonaResult(
            persona=Persona.FRUSTRATED_USER,
            confidence=0.4,
            signals=["default: no strong persona signals detected"],
        )

    winner = max(scores, key=scores.get)  # type: ignore[arg-type]
    total = sum(scores.values()) or 1.0
    confidence = round(scores[winner] / total, 2)

    return PersonaResult(
        persona=winner,
        confidence=confidence,
        signals=signal_map[winner],
    )
