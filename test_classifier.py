
from email_processing.classifier import classify_email


# Test email
subject = "Order delayed"
body = "I have a problem. My order is not received and I need a refund."

# Classify email
result = classify_email(subject, body)

print("EMAIL CLASSIFICATION")
print("--------------------")

print("Category:", result["category"])
print("Match Ratio:", result["confidence"])

print("All Category Scores:")

for category, score in result["scores"].items():
    print(category, ":", score)


