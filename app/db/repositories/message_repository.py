from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.guest import Guest
from app.db.models.conversation import Conversation
from app.db.models.message import Message


class MessageRepository:

    @staticmethod
    async def get_or_create_guest(
        db: AsyncSession,
        guest_name: str
    ) -> Guest:

        result = await db.execute(
            select(Guest).where(
                Guest.guest_name == guest_name
            )
        )

        guest = result.scalar_one_or_none()

        if guest:
            return guest

        guest = Guest(
            guest_name=guest_name
        )

        db.add(guest)

        await db.commit()
        await db.refresh(guest)

        return guest

    @staticmethod
    async def get_or_create_conversation(
        db: AsyncSession,
        guest_id: int,
        booking_ref: str,
        property_id: str
    ) -> Conversation:

        result = await db.execute(
            select(Conversation).where(
                Conversation.guest_id == guest_id,
                Conversation.booking_ref == booking_ref
            )
        )

        conversation = result.scalars().first()

        if conversation:
            return conversation

        conversation = Conversation(
            guest_id=guest_id,
            booking_ref=booking_ref,
            property_id=property_id
        )

        db.add(conversation)

        await db.commit()
        await db.refresh(conversation)

        return conversation

    @staticmethod
    async def create_message(
        db: AsyncSession,
        conversation_id: int,
        source: str,
        guest_message: str,
        query_type: str,
        drafted_reply: str,
        confidence_score: float,
        action: str
    ) -> Message:

        message = Message(
            conversation_id=conversation_id,
            source=source,
            guest_message=guest_message,
            query_type=query_type,
            drafted_reply=drafted_reply,
            confidence_score=confidence_score,
            action=action
        )

        db.add(message)

        await db.commit()
        await db.refresh(message)

        return message