#!/usr/bin/env python3
"""Interactive CLI for the CloudSync Pro Customer Support Agent."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

from src.agent import SupportAgent
from src.rag import KnowledgeBase

console = Console()


def print_banner() -> None:
    console.print(
        Panel.fit(
            "[bold cyan]CloudSync Pro[/bold cyan] — Intelligent Customer Support Agent\n"
            "Type your question, or use: [dim]quit[/dim] | [dim]reset[/dim] | "
            "[dim]feedback yes/no[/dim] | [dim]handoff[/dim]",
            border_style="cyan",
        )
    )


def display_response(result) -> None:
    persona_color = {
        "Technical Expert": "blue",
        "Frustrated User": "yellow",
        "Business Executive": "green",
    }
    color = persona_color.get(result.persona.persona.value, "white")

    console.print()
    console.print(Panel(f"[bold]{result.user_message}[/bold]", title="You", border_style="white"))

    console.print(
        f"  [dim]Detected Persona:[/dim] [{color}]{result.persona.persona.value}[/{color}] "
        f"(confidence: {result.persona.confidence})"
    )
    if result.persona.signals:
        console.print(f"  [dim]Signals:[/dim] {', '.join(result.persona.signals)}")

    if result.sources:
        table = Table(title="Retrieved Sources", show_header=True, header_style="bold")
        table.add_column("Source", style="cyan")
        table.add_column("Section")
        table.add_column("Page", justify="center")
        table.add_column("Score", justify="right")
        for src in result.sources:
            table.add_row(
                src["source"],
                src["section"],
                str(src["page"]) if src["page"] is not None else "—",
                f"{src['score']:.3f}",
            )
        console.print(table)
    else:
        console.print("  [dim]No sources retrieved[/dim]")

    if result.escalated:
        console.print(Panel(
            "[bold red]ESCALATED TO HUMAN SUPPORT[/bold red]\n"
            + "\n".join(f"• {r}" for r in result.escalation_reasons),
            border_style="red",
        ))

    console.print(Panel(Markdown(result.response), title="Agent Response", border_style="green"))

    if result.handoff_summary:
        console.print(Panel(
            json.dumps(result.handoff_summary.to_dict(), indent=2),
            title="Handoff Summary",
            border_style="red",
        ))


def main() -> None:
    print_banner()

    chroma_path = Path("./chroma_db")
    if not chroma_path.exists():
        console.print("[yellow]Knowledge base not indexed. Building index...[/yellow]")
        from scripts.build_kb import main as build_kb
        build_kb()

    kb = KnowledgeBase()
    agent = SupportAgent(kb)
    last_handoff = None

    while True:
        try:
            user_input = console.input("\n[bold cyan]You:[/bold cyan] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye![/dim]")
            break

        if not user_input:
            continue

        lower = user_input.lower()
        if lower in ("quit", "exit", "q"):
            console.print("[dim]Goodbye![/dim]")
            break
        if lower == "reset":
            agent.reset()
            last_handoff = None
            console.print("[dim]Conversation reset.[/dim]")
            continue
        if lower.startswith("feedback "):
            satisfied = lower.endswith("yes") or lower.endswith("y")
            agent.record_feedback(satisfied)
            console.print(f"[dim]Feedback recorded: {'satisfied' if satisfied else 'not satisfied'}[/dim]")
            continue
        if lower == "handoff" and last_handoff:
            console.print(json.dumps(last_handoff.to_dict(), indent=2))
            continue

        result = agent.process_message(user_input)
        if result.handoff_summary:
            last_handoff = result.handoff_summary
        display_response(result)


if __name__ == "__main__":
    main()
