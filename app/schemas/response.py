from uuid import UUID

from pydantic import BaseModel


class MessageResponseSchema(BaseModel):
    message_id: UUID

    query_type: str

    drafted_reply: str

    confidence_score: float

    action: str