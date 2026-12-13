"""C8 Adaptive Prompt Service.

C8 generates the follow-up question for every turn after the first. It does not
decide when a session ends — C3 owns the turn limit and the coverage rules, so a
model that misbehaves can never trap a student in a loop.

`build_request` is the only place in the codebase that assembles something to
send to E3. Audit that one function and you know everything that leaves the
university. What it may carry is fixed by interface I9 in the approved design:
the session's answers, the major, the rotation number, and whether this is a
return to the same employer. No names, no student IDs, no employer name, no
supervisor evaluation.

The depth verdict is used to choose the next question and then thrown away. It
is never returned to the caller's stored record, never shown to the student, and
never reaches a grade. That is CON-01, CON-02 and CON-04, and three interviewees
asked for it specifically.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from .bearcats import E3Unavailable, call_model
from .config import Settings, get_settings
from .prompts import AREAS, FixedPrompt, fallback_prompt, opening_prompt

VERDICTS = ("thin", "adequate", "sufficient")


@dataclass(frozen=True)
class AnsweredTurn:
    turn_number: int
    area: str
    prompt_text: str
    answer_text: str
    is_followup: bool = False


@dataclass(frozen=True)
class SessionContext:
    """Everything C8 is allowed to know.

    There is deliberately no student id, no name and no employer name on this
    object. If a field is not here, it cannot reach E3 by accident.
    """

    rotation_number: int
    major: str | None = None
    same_employer: bool = False
    answers: list[AnsweredTurn] = field(default_factory=list)


@dataclass(frozen=True)
class NextQuestion:
    area: str
    text: str
    source: str           # "fixed" or "adaptive"
    prompt_id: str | None  # set only for fixed prompts
    is_followup: bool
    fallback_used: bool = False
    fallback_reason: str | None = None


# --- coverage and area selection ---------------------------------------------


def followups_used(answers: list[AnsweredTurn], area: str) -> int:
    return sum(1 for a in answers if a.area == area and a.is_followup)


def area_is_closed(answers: list[AnsweredTurn], area: str, max_followups: int) -> bool:
    """An area is done when it has an answer and no probes remain."""
    answered = [a for a in answers if a.area == area]
    if not answered:
        return False
    return followups_used(answers, area) >= max_followups


def covered_areas(answers: list[AnsweredTurn], max_followups: int) -> set[str]:
    return {a for a in AREAS if area_is_closed(answers, a, max_followups)}


def working_area(answers: list[AnsweredTurn], max_followups: int) -> str | None:
    """Which area the next question belongs to.

    Stay with the area just answered while probes remain for it; otherwise move
    to the first area with no answer yet. Returns None when all three are done.

    The bug this shape exists to prevent: treating an area as covered the moment
    it has any answer at all. That makes a follow-up impossible, so "it was fine"
    would be accepted and passed straight through — exactly the behaviour the
    whole feature exists to fix.
    """
    if answers:
        last = answers[-1].area
        if not area_is_closed(answers, last, max_followups):
            return last

    for area in AREAS:
        if not any(a.area == area for a in answers):
            return area

    for area in AREAS:
        if not area_is_closed(answers, area, max_followups):
            return area

    return None


def coverage_complete(answers: list[AnsweredTurn], max_followups: int) -> bool:
    return working_area(answers, max_followups) is None


# --- the single outbound point ------------------------------------------------


def build_request(context: SessionContext, area: str, followups_remaining: int) -> dict:
    """Assemble the only thing that is ever sent to E3.

    Everything here is either a number, a flag, a course of study, or text the
    student typed. Nothing identifies the student, the employer or the advisor.
    """
    exchange = [
        {
            "area": a.area,
            "question": a.prompt_text,
            "answer": a.answer_text,
            "was_followup": a.is_followup,
        }
        for a in context.answers
    ]

    content = json.dumps(
        {
            "rotation_number": context.rotation_number,
            "major": context.major,
            "returning_to_same_employer": context.same_employer,
            "working_area": area,
            "followups_remaining_in_this_area": followups_remaining,
            "exchange_so_far": exchange,
        },
        ensure_ascii=False,
    )

    return {"content": content}


# --- parsing ------------------------------------------------------------------

_FENCE = re.compile(r"^\s*```(?:json)?\s*|\s*```\s*$", re.IGNORECASE)


def parse_model_reply(raw: str) -> tuple[str, str]:
    """Return (verdict, question) or raise E3Unavailable.

    A reply we cannot read is treated exactly like an unreachable service: C3
    serves a C4 prompt and the student carries on.
    """
    cleaned = _FENCE.sub("", raw.strip())

    try:
        data = json.loads(cleaned)
    except ValueError as exc:
        raise E3Unavailable("reply was not JSON") from exc

    if not isinstance(data, dict):
        raise E3Unavailable("reply was not an object")

    verdict = str(data.get("verdict", "")).strip().lower()
    question = str(data.get("question", "")).strip()

    if verdict not in VERDICTS:
        raise E3Unavailable(f"unknown verdict: {verdict!r}")
    if not question:
        raise E3Unavailable("reply had no question")

    return verdict, question


# --- the entry point ----------------------------------------------------------


def next_question(
    context: SessionContext,
    *,
    settings: Settings | None = None,
    model_caller=None,
) -> NextQuestion | None:
    """The next question to serve, or None when all three areas are done.

    Never raises. Any failure anywhere in the E3 path falls back to a C4 prompt,
    because a student must be able to finish a reflection whether or not a third
    party is answering.
    """
    settings = settings or get_settings()
    # Resolved here rather than as a default argument so tests and callers can
    # substitute E3 without reaching the network.
    caller = model_caller if model_caller is not None else call_model
    max_followups = settings.max_followups_per_area

    area = working_area(context.answers, max_followups)
    if area is None:
        return None

    answered_this_area = [a for a in context.answers if a.area == area]

    # Turn one for an area is always a fixed opening question: there is nothing
    # for a model to react to yet.
    if not answered_this_area:
        prompt = opening_prompt(area, same_employer=context.same_employer)
        return NextQuestion(
            area=area,
            text=prompt.text,
            source="fixed",
            prompt_id=prompt.id,
            is_followup=False,
        )

    remaining = max_followups - followups_used(context.answers, area)

    if not settings.adaptive_enabled:
        return _fallback(area, "adaptive disabled")

    try:
        raw = caller(build_request(context, area, remaining), settings)
        verdict, question = parse_model_reply(raw)
    except E3Unavailable as exc:
        return _fallback(area, str(exc))

    # The verdict routes the next turn and is then discarded. It is not returned
    # here, not stored, and not shown.
    if verdict == "sufficient":
        advanced = _advance(context, max_followups, area)
        if advanced is not None:
            return advanced
        return None

    return NextQuestion(
        area=area,
        text=question,
        source="adaptive",
        prompt_id=None,
        is_followup=True,
    )


def _advance(
    context: SessionContext, max_followups: int, finished_area: str
) -> NextQuestion | None:
    """Open the next uncovered area with its fixed opening question."""
    for area in AREAS:
        if area == finished_area:
            continue
        if not any(a.area == area for a in context.answers):
            prompt = opening_prompt(area, same_employer=context.same_employer)
            return NextQuestion(
                area=area,
                text=prompt.text,
                source="fixed",
                prompt_id=prompt.id,
                is_followup=False,
            )
    return None


def _fallback(area: str, reason: str) -> NextQuestion:
    prompt = fallback_prompt(area)
    return NextQuestion(
        area=area,
        text=prompt.text,
        source="fixed",
        prompt_id=prompt.id,
        is_followup=True,
        fallback_used=True,
        fallback_reason=reason,
    )
