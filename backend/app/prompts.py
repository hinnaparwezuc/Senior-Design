"""C4 Prompt Store.

Two jobs, both of them fixed text that never involves a model:

  1. The opening question for each area. C8 cannot write turn one, because the
     student has not said anything for it to react to yet.
  2. The fallback question for each area, used when E3 is unreachable, returns
     something unusable, or C8 is switched off. A student is never blocked from
     finishing because a third party is down.

Wording is provisional. "C4 question wording and coverage criteria" is still an
open CEAS decision in the approved design. Where a line below came from the
interviews, the source is named so it is not silently rewritten later.
"""

from __future__ import annotations

from dataclasses import dataclass

AREAS = ("accomplishment", "challenge", "goal")

AREA_LABELS = {
    "accomplishment": "something that went well",
    "challenge": "something difficult",
    "goal": "what you are working toward",
}


@dataclass(frozen=True)
class FixedPrompt:
    id: str
    area: str
    text: str


# --- Opening questions --------------------------------------------------------

_OPENING = {
    "accomplishment": FixedPrompt(
        id="open.accomplishment.v1",
        area="accomplishment",
        text="Describe something you did on this rotation that you would be willing "
        "to walk someone through. What was your part in it?",
    ),
    "challenge": FixedPrompt(
        id="open.challenge.v1",
        area="challenge",
        # Tahreem Khan: students skip challenges and report only successes.
        text="What was the hardest part of this stretch of the rotation, and how "
        "did you handle it?",
    ),
    "goal": FixedPrompt(
        id="open.goal.v1",
        area="goal",
        # Netsanet Thompson: keep the menu, add a line that makes a generic goal
        # specific. Clara Mouchenier: ask why a goal went unmet, not only whether.
        text="What are you trying to get better at right now? If a goal you set "
        "earlier has changed or gone unmet, say what happened.",
    ),
}

# Returning to the same employer. Samarth Edlabadkar gave this wording almost
# verbatim: what changed between last year and this year, and what did you do
# differently. Three students asked for a different question set on a return.
_OPENING_SAME_EMPLOYER = {
    "accomplishment": FixedPrompt(
        id="open.accomplishment.return.v1",
        area="accomplishment",
        text="You are back with the same employer. What are you doing now that you "
        "could not do, or did differently, at the end of your last rotation?",
    ),
    "challenge": FixedPrompt(
        id="open.challenge.return.v1",
        area="challenge",
        text="What is harder this time than it was last rotation, now that more is "
        "expected of you?",
    ),
    "goal": FixedPrompt(
        id="open.goal.return.v1",
        area="goal",
        text="Your goals from last rotation carried over or they did not. Which, "
        "and what are you working toward now that is new?",
    ),
}

# --- Fallback questions -------------------------------------------------------
# Used when E3 does not answer. Deliberately open rather than specific, because a
# fixed prompt cannot know what the student just wrote.

_FALLBACK = {
    "accomplishment": FixedPrompt(
        id="fallback.accomplishment.v1",
        area="accomplishment",
        text="Add what you left out: who else was involved, what you tried first, "
        "or what you would do differently next time.",
    ),
    "challenge": FixedPrompt(
        id="fallback.challenge.v1",
        area="challenge",
        text="Say more about what made it difficult, and what you did when your "
        "first approach did not work.",
    ),
    "goal": FixedPrompt(
        id="fallback.goal.v1",
        area="goal",
        text="Make that concrete. What would you have to do in the next few weeks "
        "for this to count as progress?",
    ),
}


def opening_prompt(area: str, *, same_employer: bool = False) -> FixedPrompt:
    """The first question for an area. Never comes from a model."""
    if area not in AREAS:
        raise ValueError(f"unknown area: {area}")
    table = _OPENING_SAME_EMPLOYER if same_employer else _OPENING
    return table[area]


def fallback_prompt(area: str) -> FixedPrompt:
    """The question C3 serves when E3 is unavailable or unusable."""
    if area not in AREAS:
        raise ValueError(f"unknown area: {area}")
    return _FALLBACK[area]


def all_prompts() -> list[FixedPrompt]:
    return [*_OPENING.values(), *_OPENING_SAME_EMPLOYER.values(), *_FALLBACK.values()]
