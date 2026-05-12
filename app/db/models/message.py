from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    Float,
    DateTime,
    Text
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column
)

from app.db.base import Base


class Message(Base):

    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    conversation_id: Mapped[int] = mapped_column(
        ForeignKey("conversations.id")
    )

    source: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    guest_message: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    query_type: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    drafted_reply: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    confidence_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    action: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    final_reply: Mapped[str] = mapped_column(
        Text,
        nullable=True
    )

    is_agent_edited: Mapped[bool] = mapped_column(
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )