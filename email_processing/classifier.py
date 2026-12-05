
# Step 4: Email Classification

# Define keywords for each category
EMAIL_CATEGORIES = {

    "Inquiry": [
        "price",
        "pricing",
        "product",
        "services",
        "information",
        "details",
        "quotation",
        "interested"
    ],

    "Complaint": [
        "complaint",
        "problem",
        "issue",
        "not working",
        "delayed",
        "not received",
        "bad service",
        "refund"
    ],

    "Meeting Request": [
        "meeting",
        "schedule",
        "appointment",
        "discuss",
        "available",
        "call",
        "meet"
    ],

    "Job Application": [
        "job application",
        "resume",
        "cv",
        "hiring",
        "job opening",
        "position",
        "applying"
    ],

    "Technical Support": [
        "login",
        "password",
        "technical issue",
        "error",
        "account access",
        "unable to access",
        "bug"
    ]
}


def classify_email(subject, body):

    # Combine subject and body
    text = (subject + " " + body).lower()

    scores = {}

    # Count matching keywords
    for category, keywords in EMAIL_CATEGORIES.items():

        score = 0

        for keyword in keywords:

            if keyword in text:
                score += 1

        scores[category] = score

    # Find the category with highest score
    best_category = max(scores, key=scores.get)

    # If no keywords match, classify as General
    if scores[best_category] == 0:
        best_category = "General"

    return {
        "category": best_category,
        "confidence": (
            scores[best_category] /
            max(1, len(EMAIL_CATEGORIES[best_category]))
        ),
        "scores": scores
    }
