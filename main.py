
import base64
import re
from email.message import EmailMessage
from email.utils import parseaddr

from googleapiclient.discovery import build

from imap_connection import (
    authenticate_gmail,
    connect_gmail,
    fetch_unread_emails
)

from rag.email_reply_generator import generate_email_reply


# Categories eligible for AI-generated replies
ALLOWED_CATEGORIES = {
    "Inquiry",
    "Complaint",
    "Meeting Request",
    "Technical Support"
}

# Words and phrases commonly found in automated emails
SKIP_KEYWORDS = [
    "unsubscribe",
    "newsletter",
    "weekly digest",
    "job alert",
    "job recommendation",
    "promotional offer",
    "marketing email",
    "your weekly update"
]

# Common automated sender names
AUTOMATED_SENDERS = [
    "noreply",
    "no-reply",
    "donotreply",
    "notification",
    "notifications"
]


def should_generate_reply(email_data):
    """Decide whether an email should receive an AI-generated reply."""

    sender = email_data.get("sender", "").lower()
    subject = email_data.get("subject", "").lower()
    body = email_data.get("body", "").lower()

    classification = email_data.get("classification", {})
    category = classification.get("category", "")

    # Skip automated senders
    sender_address = parseaddr(sender)[1].lower()
    sender_name = parseaddr(sender)[0].lower()

    for keyword in AUTOMATED_SENDERS:
        if keyword in sender_address or keyword in sender_name:
            print("Skipped: Automated sender")
            return False

    # Skip newsletters, promotions and job alerts
    combined_text = f"{subject} {body}"

    for keyword in SKIP_KEYWORDS:
        if keyword in combined_text:
            print(f"Skipped: Matched '{keyword}'")
            return False

    # Skip unsupported categories
    if category not in ALLOWED_CATEGORIES:
        print(f"Skipped: Category is {category}")
        return False

    # Skip emails without a valid sender address
    if not sender_address or "@" not in sender_address:
        print("Skipped: Invalid sender address")
        return False

    return True


def create_gmail_draft(service, recipient, subject, reply_body):
    """Save an email reply as a Gmail draft. Does not send it."""

    message = EmailMessage()

    message["To"] = recipient

    if subject.lower().startswith("re:"):
        message["Subject"] = subject
    else:
        message["Subject"] = f"Re: {subject}"

    message.set_content(reply_body)

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode("utf-8")

    draft_body = {
        "message": {
            "raw": encoded_message
        }
    }

    result = service.users().drafts().create(
        userId="me",
        body=draft_body
    ).execute()

    return result.get("id")


def main():

    print("\n===================================")
    print("     AI EMAIL AUTOMATION SYSTEM")
    print("===================================\n")

    email_address = input(
        "Enter your Gmail address: "
    ).strip()

    mail = None

    try:
        # Step 1: Authenticate Gmail
        print("\n1. Authenticating Gmail...")

        creds = authenticate_gmail()

        # Step 2: Connect to Gmail IMAP
        print("\n2. Connecting to Gmail inbox...")

        mail = connect_gmail(creds, email_address)

        # Step 3: Connect to Gmail API for draft creation
        print("\n3. Connecting to Gmail Draft service...")

        service = build(
            "gmail",
            "v1",
            credentials=creds,
            cache_discovery=False
        )

        # Step 4: Fetch unread emails
        print("\n4. Fetching unread emails...")

        emails = fetch_unread_emails(mail, limit=5)

        print(f"\nTotal emails fetched: {len(emails)}")

        drafts_created = 0
        skipped = 0
        failed = 0

        # Step 5: Process each email
        for index, email_data in enumerate(emails, start=1):

            print("\n-----------------------------------")
            print(f"Processing email {index}")
            print("-----------------------------------")

            if not should_generate_reply(email_data):
                skipped += 1
                continue

            try:
                sender = email_data["sender"]
                recipient = parseaddr(sender)[1]

                subject = email_data.get("subject", "")
                body = email_data.get("body", "")

                print("Generating AI reply...")

                reply = generate_email_reply(
                    subject,
                    body
                )

                print("\nGenerated reply:")
                print(reply)

                print("\nSaving Gmail draft...")

                draft_id = create_gmail_draft(
                    service,
                    recipient,
                    subject,
                    reply
                )

                print("Draft created successfully!")
                print("Draft ID:", draft_id)

                drafts_created += 1

            except Exception as error:
                failed += 1
                print("Could not process this email:", error)

        # Step 6: Display summary
        print("\n===================================")
        print("          FINAL SUMMARY")
        print("===================================")

        print("Emails fetched:", len(emails))
        print("Drafts created:", drafts_created)
        print("Emails skipped:", skipped)
        print("Failed:", failed)

        print("\nCheck your Gmail Drafts folder.")
        print("No emails were sent automatically.")

    except Exception as error:
        print("\nSystem error:", error)

    finally:
        if mail:
            try:
                mail.logout()
            except Exception:
                pass


if __name__ == "__main__":
    main()
