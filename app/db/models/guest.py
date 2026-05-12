from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Guest(Base):

    __tablename__ = "guests"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    guest_name: Mapped[str] = mapped_column(
        String,
        nullable=False
    )