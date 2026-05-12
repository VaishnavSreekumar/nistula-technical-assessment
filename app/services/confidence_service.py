class ConfidenceService:

    @staticmethod
    def calculate_confidence(
        query_type: str,
        drafted_reply: str
    ) -> float:

        confidence = 0.5

        if query_type != "general_enquiry":
            confidence += 0.2

        if len(drafted_reply) > 40:
            confidence += 0.15

        if query_type == "complaint":
            confidence -= 0.3

        return round(
            min(max(confidence, 0.0), 1.0),
            2
        )