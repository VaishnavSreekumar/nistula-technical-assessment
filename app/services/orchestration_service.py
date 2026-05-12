from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.inbound import InboundMessageSchema
from app.schemas.normalized import UnifiedMessageSchema
from app.schemas.response import MessageResponseSchema

from app.services.classifier_service import (
    QueryClassifierService
)

from app.services.safety_service import (
    SafetyService
)

from app.services.property_context_service import (
    PropertyContextService
)

from app.services.ai_service import AIService

from app.services.confidence_service import (
    ConfidenceService
)

from app.db.repositories.message_repository import (
    MessageRepository
)

from app.utils.helpers import logger


class OrchestrationService:

    @staticmethod
    async def process_message(
        payload: InboundMessageSchema,
        db: AsyncSession
    ) -> MessageResponseSchema:

        logger.info(
            "Starting message orchestration pipeline"
        )

        # ----------------------------------------
        # SAFETY + CLASSIFICATION
        # ----------------------------------------

        action = None

        if (
            SafetyService.requires_immediate_escalation(
                payload.message
            )
        ):

            query_type = "complaint"
            action = "escalate"

            logger.warning(
                "Critical safety escalation triggered"
            )

        else:

            query_type = QueryClassifierService.classify(
                payload.message
            )

        # ----------------------------------------
        # NORMALIZATION
        # ----------------------------------------

        normalized_message = UnifiedMessageSchema(
            message_id=uuid4(),
            source=payload.source,
            guest_name=payload.guest_name,
            message_text=payload.message,
            timestamp=payload.timestamp,
            booking_ref=payload.booking_ref,
            property_id=payload.property_id,
            query_type=query_type
        )

        logger.info(
            f"Message normalized with query_type={query_type}"
        )

        # ----------------------------------------
        # PROPERTY CONTEXT
        # ----------------------------------------

        property_context = (
            PropertyContextService.get_property_context(
                payload.property_id
            )
        )

        logger.info(
            "Property context loaded successfully"
        )

        # ----------------------------------------
        # AI RESPONSE GENERATION
        # ----------------------------------------

        drafted_reply = (
            await AIService.generate_reply(
                guest_name=payload.guest_name,
                message=payload.message,
                query_type=query_type,
                property_context=property_context
            )
        )

        logger.info(
            "AI drafted response generated"
        )

        # ----------------------------------------
        # CONFIDENCE ENGINE
        # ----------------------------------------

        confidence_score = (
            ConfidenceService.calculate_confidence(
                query_type=query_type,
                drafted_reply=drafted_reply
            )
        )

        logger.info(
            f"Confidence score calculated={confidence_score}"
        )

        # ----------------------------------------
        # ACTION ROUTING
        # ----------------------------------------

        if not action:

            if query_type == "complaint" or confidence_score < 0.60:
                action = "escalate"
            elif confidence_score > 0.85:
                action = "auto_send"
            else:
                action = "agent_review"

        logger.info(
            f"Operational action determined={action}"
        )

        # ----------------------------------------
        # DATABASE PERSISTENCE
        # ----------------------------------------

        guest = await (
            MessageRepository.get_or_create_guest(
                db=db,
                guest_name=payload.guest_name
            )
        )

        conversation = await (
            MessageRepository.get_or_create_conversation(
                db=db,
                guest_id=guest.id,
                booking_ref=payload.booking_ref,
                property_id=payload.property_id
            )
        )

        await MessageRepository.create_message(
            db=db,
            conversation_id=conversation.id,
            source=payload.source,
            guest_message=payload.message,
            query_type=query_type,
            drafted_reply=drafted_reply,
            confidence_score=confidence_score,
            action=action
        )

        logger.info(
            "Message persisted successfully"
        )

        # ----------------------------------------
        # FINAL RESPONSE
        # ----------------------------------------

        return MessageResponseSchema(
            message_id=normalized_message.message_id,
            query_type=query_type,
            drafted_reply=drafted_reply,
            confidence_score=confidence_score,
            action=action
        )