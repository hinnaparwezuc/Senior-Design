"""Request and response shapes for the I2 contract."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, model_validator

# BaseModel: Creates structured data objects
# Field: Adds restrictions and default values
# model_validator: Validates relationships between fields
class QuestionOut(BaseModel):
    area: str
    text: str
    turn_number: int
    is_followup: bool


class PriorTurnOut(BaseModel):
    """A turn the student already answered.

    Shown back to them in-session. Two interviewees said the sharpest flaw in
    the current Canvas forms is that you cannot see the goal you set while you
    are evaluating it.
    """

    turn_number: int
    area: str
    question: str
    answer: str | None
    skipped: bool


class SessionOut(BaseModel):
    session_id: str
    placement_id: str
    status: str
    notice_acknowledged: bool
    turns_used: int
    turn_limit: int
    history: list[PriorTurnOut]
    next_question: QuestionOut | None
    started_at: datetime


class TurnIn(BaseModel):
    answer_text: str | None = Field(default=None, max_length=20_000)
    skipped: bool = False
    # The "this does not fit" control. Logged as a count only: no question text
    # and no answer text travels with it.
    flagged_not_fitting: bool = False

    @model_validator(mode="after")
    def validate_submission(self):
            has_answer = bool(self.answer_text and self.answer_text.strip())
            
            if self.skipped and has_answer:
                raise ValueError("Cannot answer and skip a question simultaneously.")
            
            if not has_answer and not self.skipped and not self.flagged_not_fitting:
                raise ValueError("Provide an answer, skip, or flag the question.")
            return self
class NoticeAckIn(BaseModel):
    session_id: str


class ReflectionOut(BaseModel):
    reflection_id: str
    placement_id: str
    submitted_at: datetime
