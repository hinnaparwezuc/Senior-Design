# ReFrame API contract (I2)

The interface between C1 and C2. Everything the front end can do is here.

- Base path `/v1`. JSON in, JSON out, HTTPS only.
- Identity comes from the session token, never from the request body.
- `404` covers both "does not exist" and "not yours", with the same body, so
  callers cannot discover records by probing.

**Status:** the session endpoints are implemented. The rest is specified only.

---

## Implemented

### `POST /v1/placements/{placement_id}/reflection-sessions`

Start a reflection, or return the open one if there is already one for this
placement. Only one can be open at a time.

`201` → [SessionState](#sessionstate)

### `GET /v1/reflection-sessions/{session_id}`

Current state: the pending question, and everything answered so far.

`200` → [SessionState](#sessionstate)

### `POST /v1/reflection-sessions/{session_id}/turns`

Answer the pending question. The next question comes back in the same response,
so there is no second call.

```json
{
  "answer_text": "string, required unless skipped",
  "skipped": false,
  "flagged_not_fitting": false
}
```

`flagged_not_fitting` is the "this does not fit" button. Only the flag is
stored, never the question or answer text.

`200` → [SessionState](#sessionstate)
`409` session not open, or no question pending
`422` blank answer without `skipped`

### `POST /v1/reflection-sessions/{session_id}/submit`

Close the session and create the reflection.

`200` → `{ "reflection_id", "placement_id", "submitted_at" }`
`409` session not open, or nothing answered

### `DELETE /v1/reflection-sessions/{session_id}`

Abandon an open session. `204`.

### `POST /v1/notice-acknowledgments`

Record that the student saw the data-use notice.

```json
{ "session_id": "string" }
```

`204`.

### `GET /health`

`{ "status", "adaptive_enabled", "e3_configured" }`. Never returns the key.

---

## Specified, not yet built

| Endpoint | Component | Notes |
| --- | --- | --- |
| `GET /auth/login`, `GET /auth/callback`, `POST /auth/logout` | C2 / E1 | Protocol pending on IT |
| `GET /v1/me` | C2 | The signed-in caller |
| `GET /v1/reflections/{reflection_id}` | C2 / C5 | `?include=summary` for the extract |
| `GET /v1/students/{student_id}/reflections` | C2 | Own, or an assigned advisor's |
| `GET /v1/advisors/me/students` | C2 | Advisor roster |
| `POST /v1/placements/{placement_id}/evaluations` | C6 | Insert only. No matching `GET` on C6 — supervisors cannot read anything back. |

---

## SessionState

```json
{
  "session_id": "uuid",
  "placement_id": "uuid",
  "status": "open | submitted | abandoned",
  "notice_acknowledged": false,
  "turns_used": 2,
  "turn_limit": 8,
  "history": [
    {
      "turn_number": 1,
      "area": "accomplishment | challenge | goal",
      "question": "string",
      "answer": "string or null",
      "skipped": false
    }
  ],
  "next_question": {
    "area": "challenge",
    "text": "string",
    "turn_number": 3,
    "is_followup": true
  },
  "started_at": "2026-12-05T18:00:00Z"
}
```

`next_question` is `null` when the session is done — all three areas covered, or
the turn limit reached.

No depth rating, score, or prompt source appears in the response. `is_followup`
means the system is asking again, not that the answer was poor.

---

## Known gaps

### 1. No goal menu

The design calls for a fixed menu plus a free-text line. Right now the goal area
is free text only.

Needs: an `options` array on the goal area's opening question, and a
`selected_option_id` field on the turn body.

Blocked on CEAS for the menu contents.

### 2. No way to read a supervisor evaluation

Students are supposed to always see theirs. Nothing returns one. C6 cannot — it
is insert-only.

Needs: `GET /v1/placements/{placement_id}/evaluations`, for the student who owns
the placement and their assigned advisor.

Owner undecided: either C2 reads C7 directly, or a new component serves it.
Team decision, still open.
