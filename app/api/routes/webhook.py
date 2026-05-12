from fastapi import APIRouter, Depends

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.dependencies import get_db

from app.schemas.inbound import (
    InboundMessageSchema
)

from app.services.orchestration_service import (
    OrchestrationService
)

router = APIRouter(
    prefix="/webhook",
    tags=["Webhook"]
)


@router.post("/message")
async def receive_message(
    payload: InboundMessageSchema,
    db: AsyncSession = Depends(get_db)
):

    response = (
        await OrchestrationService.process_message(
            payload=payload,
            db=db
        )
    )

    return response