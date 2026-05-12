class SafetyService:

    CRITICAL_KEYWORDS = [
        "fire",
        "smoke",
        "electrical",
        "danger",
        "emergency",
        "medical",
        "power outlet",
        "gas leak"
    ]

    @staticmethod
    def requires_immediate_escalation(
        message: str
    ) -> bool:

        message = message.lower()

        return any(
            keyword in message
            for keyword in (
                SafetyService.CRITICAL_KEYWORDS
            )
        )