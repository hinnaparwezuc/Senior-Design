# ReFrame backend

FastAPI service for the CEAS co-op reflection system. Component numbering follows
`Backend_Design/ReFrame Backend Design V2`.

## Status

The application does not boot yet. What is here is the data layer, the fixed
prompts, the BearcatsGPT client and the adaptive prompt service — not the HTTP
routes that wire them together.

| Component | Files | State |
| --- | --- | --- |
| C3 Reflection Service | `app/schemas.py`, `app/deps.py` | Partial — router not written |
| C4 Prompt Store | `app/prompts.py` | Done |
| C7 Database | `app/models.py`, `app/db.py`, `app/config.py` | Done |
| C8 Adaptive Prompts | `app/adaptive.py` | Done |
| E3 BearcatsGPT client | `app/bearcats.py` | Done, never run against the live service |
| C2 Access Control | — | Not started |
| C5 Summary Generator | — | Not started |
| C6 Supervisor Evaluation | — | Not started |

`app/deps.py` is a placeholder that trusts an `X-Dev-Student-Id` request header.
It must be replaced by real C2 sign-in before any real student record touches
this service.

## Setup

Python 3.13.

```
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS and Linux
pip install -r requirements.txt
```

## Configuration

Copy the example file and fill it in:

```
cp .env.example .env
```

No BearcatsGPT API key has been issued yet, so leave `BEARCATSGPT_API_KEY`
blank. With it blank, `app/bearcats.py` raises `E3Unavailable` and C3 serves the
fixed prompts in `app/prompts.py` instead. Nothing is blocked by the missing key.

`.env` is gitignored and must never be committed.

## Data

Synthetic data only, per CON-06 and CON-08 — reflections written by the team as
if they were students on co-op. No real student writing until institutional
approval.

## Design rules this code enforces

- No depth rating, score or quality judgment is stored anywhere. `is_followup`
  records that the system asked again, not that an answer was poor.
- Identity comes from the session, never from a request body.
- "Not yours" and "does not exist" return the same `404`, so records cannot be
  found by probing.
- Supervisor evaluations are insert-only.

## API

`API.md` is the I2 contract between the front end (C1) and access control (C2).
It is what the frontend builds against.
