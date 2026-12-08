# ReFrame API contract (I2)

The interface between C1 and C2.

- Base path `/v1`. JSON in, JSON out, HTTPS only.
- Identity is never taken from the request body. The caller is whoever the
  server-validated session token says they are (R6).
- `404` is returned both for records that do not exist and for records the
  caller may not see, with an identical body, so a caller cannot discover which
  records exist by probing (R7).

**Status:** the reflection session endpoints below are implemented. Sign-in,
advisor reads and supervisor submission are specified but not yet built.

---

## Implemented

### `POST /v1/placements/{placement_id}/reflection-sessions`

Start a reflection for a placement, or return the open one if it already exists.
One open session per placement.

`201` → [SessionState](#sessionstate)

### `GET /v1/reflection-sessions/{session_id}`

Current state, including every question and answer so far. Students can read
their own earlier answers; two interviewees named the inability to see a goal
while evaluating it as the sharpest flaw in the current forms.

`200` → [SessionState](#sessionstate)

### `POST /v1/reflection-sessions/{session_id}/turns`

Answer the pending question. The answer is stored before C8 is called, so an E3
failure cannot lose it. The response carries the next question, which is a C4
prompt whenever E3 is unavailable.

```json
{
  "answer_text": "string, required unless skipped",
  "skipped": false,
  "flagged_not_fitting": false
}
```

`flagged_not_fitting` is the "this does not fit" control. It is recorded as a
flag on the turn; no question text or answer text travels with the signal. Four
interviewees asked for a way to report a misread question rather than answer it.

`200` → [SessionState](#sessionstate)
`409` session is not open, or no question is pending
`422` blank answer without `skipped`

### `POST /v1/reflection-sessions/{session_id}/submit`

Close the session and create the reflection record.

`200` → `{ "reflection_id", "placement_id", "submitted_at" }`
`409` session is not open, or nothing has been answered

### `DELETE /v1/reflection-sessions/{session_id}`

Abandon an open session. `204`.

### `POST /v1/notice-acknowledgments`

Records that the student saw what C8 sends to E3 before answering anything.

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
| `GET /auth/login`, `GET /auth/callback`, `POST /auth/logout` | C2 / E1 | Protocol pending on IT response |
| `GET /v1/me` | C2 | Who the server says the caller is |
| `GET /v1/reflections/{reflection_id}` | C2 / C5 | Optional `?include=summary` for the extractive summary |
| `GET /v1/students/{student_id}/reflections` | C2 | Student's own, or an assigned advisor's |
| `GET /v1/advisors/me/students` | C2 | Advisor roster |
| `POST /v1/placements/{placement_id}/evaluations` | C6 | Insert only. There is deliberately no matching `GET`: supervisors cannot read reflections or read back their own submission. |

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

`next_question` is `null` when the session is finished — all three areas covered
or the turn limit reached.

**What this response deliberately does not contain:** any depth rating of the
student's answer, any score, and any indication of whether a question came from
the model or the fixed prompt store. The student sees a question, not a verdict.
`is_followup` says the system is asking again, not that the answer was poor.
