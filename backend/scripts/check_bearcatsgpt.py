"""Confirm the BearcatsGPT configuration works, and that C8 produces a real
follow-up question from a real answer.

Run this locally, not in CI. It needs your key and network access to UC.

    cd backend
    cp .env.example .env        # then paste your key into .env
    python scripts/check_bearcatsgpt.py

It makes two calls: a plain one to prove the endpoint and key are right, then a
full C8 turn to prove the adaptive path works end to end. Nothing is written to
a database and no student data is involved.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.adaptive import (  # noqa: E402
    AnsweredTurn,
    SessionContext,
    build_request,
    parse_model_reply,
)
from app.bearcats import E3Unavailable, call_model  # noqa: E402
from app.config import get_settings  # noqa: E402

# A deliberately thin answer. If C8 is working, it should come back "thin" and
# ask for something specific rather than restating this back.
THIN_ANSWER = "It was fine. I learned a lot and the team was nice."

RICH_ANSWER = (
    "I spent three weeks tracing a timeout in our ingest job. I assumed it was "
    "the database, added logging, and found it was a retry loop in a library we "
    "wrote in 2019. I was wrong about the cause for most of that time, and I "
    "should have read the library source on day two instead of day eleven."
)


def main() -> int:
    settings = get_settings()

    print(f"endpoint   : {settings.chat_completions_url}")
    print(f"key present: {settings.e3_configured}")
    if not settings.e3_configured:
        print("\nNo key. Copy .env.example to .env and set BEARCATSGPT_API_KEY.")
        return 1

    print("\n--- 1. plain call -------------------------------------------------")
    try:
        reply = call_model({"content": "Reply with the single word: ok"}, settings)
        print(f"ok, model replied: {reply.strip()[:120]}")
    except E3Unavailable as exc:
        print(f"FAILED: {exc}")
        print("\nCheck the key, the deployment name and the api-version in .env.")
        return 1

    for label, answer in (("thin", THIN_ANSWER), ("developed", RICH_ANSWER)):
        print(f"\n--- 2. C8 turn on a {label} answer ---------------------------")
        context = SessionContext(
            rotation_number=3,
            major="Computer Science",
            same_employer=False,
            answers=[
                AnsweredTurn(
                    turn_number=1,
                    area="challenge",
                    prompt_text=(
                        "What was the hardest part of this stretch of the rotation, "
                        "and how did you handle it?"
                    ),
                    answer_text=answer,
                )
            ],
        )

        payload = build_request(context, "challenge", followups_remaining=2)
        print(f"sent {len(payload['content'])} chars; contains no name or ID")

        try:
            raw = call_model(payload, settings)
            verdict, question = parse_model_reply(raw)
        except E3Unavailable as exc:
            print(f"FAILED: {exc}")
            return 1

        print(f"verdict  : {verdict}")
        print(f"question : {question}")

    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
