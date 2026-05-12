from app.services.classification_rules import (
    CLASSIFICATION_RULES
)


class QueryClassifierService:

    @staticmethod
    def classify(message: str) -> str:

        message = message.lower()

        scores = {}

        for category, rules in (
            CLASSIFICATION_RULES.items()
        ):

            score = 0

            for keyword, weight in rules.items():

                if keyword in message:
                    score += weight

            scores[category] = score

        best_match = max(
            scores,
            key=scores.get
        )

        if scores[best_match] == 0:
            return "general_enquiry"

        return best_match