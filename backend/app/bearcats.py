"""E3 client: BearcatsGPT, UC's Azure OpenAI deployment.

This module does one thing: send a chat-completions request and hand back the
assistant's text. It holds no knowledge of reflections, students or sessions.
Everything that decides *what* gets sent lives in `adaptive.build_request`, so
there is exactly one place to audit what leaves the university.

Note for anyone comparing this with the sample UC IT supplied:
  * the parameter is `max_completion_tokens`, not `max_tokens` — this API
    version rejects the older name;
  * `temperature` and `top_p` are pinned to 1, which is what the deployment
    expects;
  * the sample's URL string is missing its closing quote, so it will not run as
    pasted.
"""

from __future__ import annotations

import httpx

from .config import Settings, get_settings


class E3Unavailable(RuntimeError):
    """E3 could not be reached, refused the request, or returned no usable text.

    C3 treats every instance of this the same way: serve a C4 prompt and let the
    student finish. The reason is logged; the student never sees it.
    """


SYSTEM_PROMPT = (
    "You help a university co-op student reflect by asking one short follow-up "
    "question about what they just wrote.\n"
    "\n"
    "Rules:\n"
    "- Ask exactly one question. No preamble, no praise, no criticism.\n"
    "- Never restate or paraphrase the student's answer back to them. Your "
    "question must introduce an angle or a detail they have not already "
    "mentioned, or it is useless.\n"
    "- Never grade, score, rank or characterise the student or their work.\n"
    "- Never rewrite their words or suggest how they should phrase anything.\n"
    "- Do not ask for the employer's name, a person's name, or anything covered "
    "by a non-disclosure agreement.\n"
    "- Keep the question under 30 words and in plain language.\n"
    "\n"
    "Also judge how developed the answer is, so the caller knows whether to ask "
    "again. Judge whether it is thought out and thorough, never how long it is: "
    "a short specific answer is sufficient, and a long vague one is thin.\n"
    "  thin       - little substance; names no specifics\n"
    "  adequate   - real content, but one more question would open it up\n"
    "  sufficient - developed enough; move to the next area\n"
    "\n"
    'Reply with JSON only: {"verdict": "thin|adequate|sufficient", '
    '"question": "..."}'
)


def call_model(payload: dict, settings: Settings | None = None) -> str:
    """POST one chat completion to BearcatsGPT and return the assistant text.

    Raises E3Unavailable for every failure mode, so callers have one thing to
    catch.
    """
    settings = settings or get_settings()

    if not settings.e3_configured:
        raise E3Unavailable("BEARCATSGPT_API_KEY is not set")

    body = {
        "temperature": 1,
        "top_p": 1,
        "stream": False,
        "max_completion_tokens": 5000,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": payload["content"]},
        ],
    }

    try:
        response = httpx.post(
            settings.chat_completions_url,
            headers={
                "api-key": settings.bearcatsgpt_api_key,
                "Content-Type": "application/json",
            },
            json=body,
            timeout=settings.bearcatsgpt_timeout_seconds,
        )
    except httpx.HTTPError as exc:
        raise E3Unavailable(f"request failed: {type(exc).__name__}") from exc

    if response.status_code != 200:
        raise E3Unavailable(f"status {response.status_code}")

    try:
        text = response.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, ValueError) as exc:
        raise E3Unavailable("response had no usable content") from exc

    if not text or not text.strip():
        raise E3Unavailable("empty completion")

    return text
