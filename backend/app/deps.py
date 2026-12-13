"""Caller identity.

PLACEHOLDER. C2 Access Control is not built yet. In the approved design the
caller is determined only by a server-validated token from E1, and the browser
can never choose which student it is acting as (R6).

This stub exists so C3 can be built and tested before the sign-in protocol is
settled with UC IT, which is still an open item. It reads a header, which is
exactly the thing the real system must not do.

Replace this module with C2 before anything touches a real student record.
"""

from __future__ import annotations

from fastapi import Header, HTTPException, status


def current_student_id(
    x_dev_student_id: str | None = Header(default=None, alias="X-Dev-Student-Id"),
) -> str:
    if not x_dev_student_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="not signed in",
        )
    return x_dev_student_id
