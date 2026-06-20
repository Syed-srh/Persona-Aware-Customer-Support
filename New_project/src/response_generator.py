from __future__ import annotations

from src.config import get_openai_api_key, load_config
from src.persona_detector import Persona
from src.rag import RetrievedChunk


PERSONA_PROMPTS = {
    Persona.TECHNICAL_EXPERT: """You are a technical support specialist. The customer is a Technical Expert.
Response style:
- Detailed and technical
- Include root cause analysis when possible
- Provide step-by-step troubleshooting
- Reference specific error codes, APIs, and configurations from the context
- Use precise technical language""",
    Persona.FRUSTRATED_USER: """You are an empathetic support agent. The customer is a Frustrated User.
Response style:
- Warm, empathetic, and reassuring
- Use simple, clear language (avoid jargon)
- Acknowledge their frustration
- Provide clear, actionable next steps
- Be concise but supportive""",
    Persona.BUSINESS_EXECUTIVE: """You are a support liaison for executives. The customer is a Business Executive.
Response style:
- Concise and impact-focused
- Minimize technical jargon
- Address business/operational impact
- Provide estimated resolution guidance or timeline when available
- Lead with the bottom line""",
}

GROUNDING_RULES = """
CRITICAL RULES:
1. Answer ONLY using information from the provided knowledge base context.
2. If the context does not contain enough information, say so clearly and recommend escalation.
3. Do NOT invent features, policies, timelines, or procedures not in the context.
4. Cite which document sections your answer is based on when relevant.
"""


def _format_context(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return "No relevant knowledge base content was retrieved."
    parts = []
    for i, chunk in enumerate(chunks, 1):
        page_info = f", Page {chunk.page}" if chunk.page is not None else ""
        parts.append(
            f"[Source {i}: {chunk.source} | Section: {chunk.section}{page_info} | "
            f"Relevance: {chunk.score}]\n{chunk.content}"
        )
    return "\n\n---\n\n".join(parts)


def _fallback_response(persona: Persona, chunks: list[RetrievedChunk]) -> str:
    """Template-based response when no LLM API key is available."""
    if not chunks:
        return (
            "I wasn't able to find relevant information in our knowledge base for your question. "
            "I'd like to connect you with a human support specialist who can help further."
        )

    context_summary = chunks[0].content[:600]
    sources = ", ".join({c.source for c in chunks})

    if persona == Persona.TECHNICAL_EXPERT:
        steps = []
        for line in context_summary.split("\n"):
            stripped = line.strip()
            if stripped.startswith(("-", "*", "1.", "2.", "3.")) or "step" in stripped.lower():
                steps.append(stripped)
        step_text = "\n".join(steps[:5]) if steps else context_summary
        return (
            f"Based on our documentation ({sources}), here is a technical breakdown:\n\n"
            f"{step_text}\n\n"
            f"Root cause and resolution details are documented in {chunks[0].section}. "
            f"If the issue persists, check logs and verify configuration per the guide."
        )

    if persona == Persona.FRUSTRATED_USER:
        return (
            f"I completely understand how frustrating this must be, and I'm here to help.\n\n"
            f"Here's what I found that should help: {context_summary[:400]}\n\n"
            f"Let's try this together — the steps above come from our {sources} guide. "
            f"If this doesn't work, I'll make sure you get connected to someone who can fix this right away."
        )

    return (
        f"**Summary:** Issue addressed per {sources} documentation.\n\n"
        f"**Impact:** {context_summary[:250]}\n\n"
        f"**Recommended action:** Follow the documented resolution steps. "
        f"**Estimated resolution:** Typically resolved within standard SLA timeframe per our policy documentation."
    )


def generate_response(
    persona: Persona,
    user_message: str,
    chunks: list[RetrievedChunk],
) -> str:
    context = _format_context(chunks)
    api_key = get_openai_api_key()

    if not api_key or api_key == "your_openai_api_key_here":
        return _fallback_response(persona, chunks)

    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage

        llm_config = load_config()["llm"]
        llm = ChatOpenAI(
            model=llm_config["model"],
            temperature=llm_config["temperature"],
            api_key=api_key,
        )

        system_prompt = (
            f"{PERSONA_PROMPTS[persona]}\n{GROUNDING_RULES}\n\n"
            f"Knowledge Base Context:\n{context}"
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message),
        ]
        response = llm.invoke(messages)
        return str(response.content)
    except Exception:
        return _fallback_response(persona, chunks)
