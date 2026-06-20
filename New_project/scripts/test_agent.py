"""End-to-end test script for the support agent."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agent import SupportAgent
from src.rag import KnowledgeBase

TEST_MESSAGES = [
    ("Technical Expert", "Can you explain the API authentication failure and provide error details for AUTH-401?"),
    ("Frustrated User", "I've tried everything and nothing works! I can't reset my password!!"),
    ("Business Executive", "How does this sync outage impact operations and when will it be resolved?"),
    ("Escalation - Billing", "I need a refund for my last invoice, this charge is unacceptable"),
]


def main() -> None:
    kb = KnowledgeBase()
    agent = SupportAgent(kb)

    for label, message in TEST_MESSAGES:
        print("=" * 70)
        print(f"TEST: {label}")
        print(f"Message: {message}")
        result = agent.process_message(message)
        display = result.to_display_dict()
        print(f"Persona: {display['detected_persona']} (confidence: {display['persona_confidence']})")
        print(f"Sources: {[s['source'] for s in display['retrieved_sources']]}")
        print(f"Escalated: {display['escalated']}")
        if display['escalation_reasons']:
            print(f"Reasons: {display['escalation_reasons']}")
        print(f"Response preview: {display['response'][:200]}...")
        if display['handoff_summary']:
            print(f"Handoff: {json.dumps(display['handoff_summary'], indent=2)}")
        print()
        agent.reset()


if __name__ == "__main__":
    main()
