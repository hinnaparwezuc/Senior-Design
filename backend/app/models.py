"""C7 tables.

Two rules from the approved design are enforced in the schema itself, not only
in application code:

  * No column ties an evaluation to a reflection (DR-5). A supervisor's
    evaluation and a student's reflection are joined only through the placement,
    so there is no row-level path from one to the other.
  * No column stores the model's depth judgment of an answer. The judgment is
    used to pick the next question and then discarded. `SessionTurn.is_followup`
    records a system action (this turn was a probe) and not a rating of the
    student, which is why the ceiling can be enforced without keeping a score.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


AREAS = ("accomplishment", "challenge", "goal")


class SessionStatus(str, enum.Enum):
    open = "open"
    submitted = "submitted"
    abandoned = "abandoned"


class PromptSource(str, enum.Enum):
    fixed = "fixed"       # came from C4
    adaptive = "adaptive"  # came from C8 via E3


class Student(Base):
    __tablename__ = "student"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    # Identity comes from E1 at sign-in. Nothing here is ever sent to E3.
    external_id: Mapped[str] = mapped_column(String(128), unique=True)
    major: Mapped[str | None] = mapped_column(String(128))

    placements: Mapped[list["Placement"]] = relationship(back_populates="student")


class Placement(Base):
    """One co-op rotation at one employer."""

    __tablename__ = "placement"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    student_id: Mapped[str] = mapped_column(ForeignKey("student.id"), index=True)
    rotation_number: Mapped[int] = mapped_column(Integer)
    # Kept so C3 can derive the same-employer flag. The name itself never
    # reaches E3; only the boolean does.
    employer_key: Mapped[str | None] = mapped_column(String(128))

    student: Mapped["Student"] = relationship(back_populates="placements")

    __table_args__ = (
        UniqueConstraint("student_id", "rotation_number", name="uq_placement_student_rotation"),
    )


class AdvisorAssignment(Base):
    """A student may have more than one current advisor, so this is deliberately
    NOT unique on (student_id, active). Do not 'fix' it by adding a unique index."""

    __tablename__ = "advisor_assignment"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    advisor_external_id: Mapped[str] = mapped_column(String(128), index=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("student.id"), index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (Index("ix_advisor_assignment_lookup", "advisor_external_id", "student_id"),)


class ReflectionSession(Base):
    """C3 owns this. One open session per placement at a time."""

    __tablename__ = "reflection_session"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    placement_id: Mapped[str] = mapped_column(ForeignKey("placement.id"), index=True)
    status: Mapped[str] = mapped_column(String(16), default=SessionStatus.open.value)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    notice_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)

    turns: Mapped[list["SessionTurn"]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="SessionTurn.turn_number"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('open','submitted','abandoned')", name="ck_session_status"
        ),
        # One open session per placement. Partial index on Postgres; harmless elsewhere.
        Index(
            "uq_session_open_placement",
            "placement_id",
            unique=True,
            postgresql_where=text("status = 'open'"),
            sqlite_where=text("status = 'open'"),
        ),
    )


class SessionTurn(Base):
    """One question and the answer to it.

    `is_followup` exists so C3 can enforce the two-probe ceiling per area. It is
    a record of what the system did, not a score of how the student wrote.
    """

    __tablename__ = "session_turn"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("reflection_session.id", ondelete="CASCADE"), index=True
    )
    turn_number: Mapped[int] = mapped_column(Integer)
    area: Mapped[str] = mapped_column(String(32))
    prompt_text: Mapped[str] = mapped_column(Text)
    prompt_source: Mapped[str] = mapped_column(String(16))
    prompt_id: Mapped[str | None] = mapped_column(String(64))
    answer_text: Mapped[str | None] = mapped_column(Text)
    is_followup: Mapped[bool] = mapped_column(Boolean, default=False)
    skipped: Mapped[bool] = mapped_column(Boolean, default=False)
    # The "this does not fit" control. No question or answer text is logged with it.
    flagged_not_fitting: Mapped[bool] = mapped_column(Boolean, default=False)
    answered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    session: Mapped["ReflectionSession"] = relationship(back_populates="turns")

    __table_args__ = (
        UniqueConstraint("session_id", "turn_number", name="uq_turn_session_number"),
        CheckConstraint("area IN ('accomplishment','challenge','goal')", name="ck_turn_area"),
        CheckConstraint(
            "prompt_source IN ('fixed','adaptive')", name="ck_turn_prompt_source"
        ),
        # A fixed prompt must name its C4 entry; an adaptive one must not.
        CheckConstraint(
            "(prompt_source = 'fixed' AND prompt_id IS NOT NULL) OR "
            "(prompt_source = 'adaptive' AND prompt_id IS NULL)",
            name="ck_turn_prompt_provenance",
        ),
    )


class Reflection(Base):
    """The submitted result of a session."""

    __tablename__ = "reflection"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    placement_id: Mapped[str] = mapped_column(ForeignKey("placement.id"), index=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("reflection_session.id"), unique=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class SupervisorEvaluation(Base):
    """C6 inserts these under a restricted role.

    Deliberately carries no reflection_id. The only join to a student's writing
    is through the placement, which keeps the two records separable (DR-5).
    """

    __tablename__ = "supervisor_evaluation"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    placement_id: Mapped[str] = mapped_column(ForeignKey("placement.id"), index=True)
    supervisor_external_id: Mapped[str] = mapped_column(String(128))
    body: Mapped[str] = mapped_column(Text)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
