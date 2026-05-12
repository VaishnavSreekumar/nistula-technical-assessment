from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Conversation(Base):

    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    guest_id: Mapped[int] = mapped_column(
        ForeignKey("guests.id")
    )

    booking_ref: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    property_id: Mapped[str] = mapped_column(
        String,
        nullable=False
    )