from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class UnifiedMessageSchema(BaseModel):
    message_id: UUID

    source: str

    guest_name: str

    message_text: str

    timestamp: datetime

    booking_ref: str

    property_id: str

    query_type: str