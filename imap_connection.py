
import os
import imaplib
import email

from email.header import decode_header
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from email_processing.email_parser import parse_email
from email_processing.classifier import classify_email


IMAP_SERVER = "imap.gmail.com"
IMAP_PORT = 993

SCOPES = ["https://mail.google.com/"]


def authenticate_gmail():

    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json", SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return creds


def connect_gmail(creds, email_address):

    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)

    auth_string = (
        f"user={email_address}\x01"
        f"auth=Bearer {creds.token}\x01\x01"
    )

    mail.authenticate(
        "XOAUTH2",
        lambda challenge: auth_string.encode("utf-8")
    )

    print("Gmail IMAP connection successful!")

    return mail


def fetch_unread_emails(mail, limit=5):

    status, _ = mail.select("INBOX", readonly=True)

    if status != "OK":
        print("Could not open inbox.")
        return []

    status, messages = mail.search(None, "UNSEEN")

    if status != "OK":
        print("Could not retrieve unread emails.")
        return []

    email_ids = messages[0].split()

    if not email_ids:
        print("No unread emails found.")
        return []

    latest_ids = email_ids[-limit:]

    fetched_emails = []

    for email_id in reversed(latest_ids):

        status, msg_data = mail.fetch(
            email_id,
            "(BODY.PEEK[])"
        )

        if status != "OK":
            continue

        for response in msg_data:

            if not isinstance(response, tuple):
                continue

            email_data = parse_email(response[1])

            classification = classify_email(
                email_data["subject"],
                email_data["body"]
            )

            email_data["classification"] = classification

            fetched_emails.append(email_data)

            print("\n-----------------------------")
            print("SENDER:", email_data["sender"])
            print("SUBJECT:", email_data["subject"])
            print("CATEGORY:", classification["category"])
            print("CONFIDENCE:", classification["confidence"])
            print("BODY:", email_data["body"][:300])

    return fetched_emails


def main():

    print("AI EMAIL AUTOMATION SYSTEM")
    print("==========================")

    email_address = input(
        "Enter your Gmail address: "
    ).strip()

    mail = None

    try:

        creds = authenticate_gmail()

        mail = connect_gmail(creds, email_address)

        emails = fetch_unread_emails(mail)

        print(f"\nTotal unread emails processed: {len(emails)}")

    except Exception as e:

        print("\nError occurred:", str(e))

    finally:

        if mail:
            try:
                mail.logout()
            except Exception:
                pass


if __name__ == "__main__":
    main()
