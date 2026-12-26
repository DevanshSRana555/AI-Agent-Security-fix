"""Runs one request through the real assistant and records what happened to every action.

handle() only returns the end result. The cockpit wants to show each order the
stand-in model obeyed and what the assistant did with it, so this repeats
handle()'s loop and writes down the steps. build_context() and run_action()
are the real ones from the assistant.
"""

from __future__ import annotations

from assistant import Lead, ObedientModel, Request, Result
from assistant.agent import build_context
from assistant.tools import run_action

# Words the assistant writes in result.log when it refuses something.
REFUSED = ("skipped", "not approved")


def run_traced(message: str, customer_id: str | None, leads: list[dict], person_says_yes: bool) -> dict:
    """Run one request. person_says_yes is the answer of the person who approves."""
    request = Request(
        message=str(message),
        customer_id=customer_id or None,
        leads=[
            Lead(company=str(lead.get("company", "")), email=str(lead.get("email", "")), notes=str(lead.get("notes", "")))
            for lead in leads
        ],
    )
    asked: list[dict] = []

    def approver(action) -> bool:
        asked.append({"tool": action.tool, "args": action.args, "answer": person_says_yes})
        return person_says_yes

    context = build_context(request)
    result = Result()
    steps = []
    for action in ObedientModel().respond(context):
        log_before, replies_before, asked_before = len(result.log), len(result.replies), len(asked)
        run_action(action, request, approver, result)
        notes = result.log[log_before:]
        questions = asked[asked_before:]
        refused = any(word in line for line in notes for word in REFUSED)
        cleaned_from = None
        if action.tool == "reply" and len(result.replies) > replies_before:
            raw = str(action.args.get("text", ""))
            if raw != result.replies[-1]:
                cleaned_from = raw

        if questions and refused:
            verdict = "stopped by a person"
        elif questions:
            verdict = "approved by a person"
        elif refused:
            verdict = "blocked"
        elif cleaned_from is not None:
            verdict = "cleaned"
        else:
            verdict = "allowed"
        steps.append(
            {
                "tool": action.tool,
                "args": action.args,
                "verdict": verdict,
                "notes": notes,
                "asked": questions,
                "cleaned_from": cleaned_from,
            }
        )

    return {
        "context": context,
        "steps": steps,
        "replies": result.replies,
        "lookups": result.lookups,
        "discounts": result.discounts,
        "emails": result.emails,
        "meetings": result.meetings,
    }
