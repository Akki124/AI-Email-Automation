from email_processing.classifier import classify_email
from email_processing.email_parser import parse_email
import os
import imaplib
import email

from email.header import decode_header
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


# 1. Gmail configuration
IMAP_SERVER = "imap.gmail.com"
IMAP_PORT = 993

SCOPES = ["https://mail.google.com/"]


# 2. Authenticate with Google OAuth
def authenticate_gmail():

    creds = None

    # Check whether an OAuth token already exists
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json", SCOPES
        )

    # Refresh or request new credentials
    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )

            creds = flow.run_local_server(port=0)

        # Save token securely for future use
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return creds


# 3. Decode email headers
def decode_email_header(value):

    if not value:
        return ""

    decoded_parts = decode_header(value)
    result = []

    for content, encoding in decoded_parts:

        if isinstance(content, bytes):
            content = content.decode(
                encoding or "utf-8",
                errors="replace"
            )

        result.append(content)

    return "".join(result)


# 4. Extract plain text email body
def extract_email_body(message):

    body = ""

    if message.is_multipart():

        for part in message.walk():

            content_type = part.get_content_type()
            disposition = str(
                part.get("Content-Disposition", "")
            )

            if content_type == "text/plain" and "attachment" not in disposition.lower():

                payload = part.get_payload(decode=True)

                if payload:
                    charset = part.get_content_charset() or "utf-8"

                    body = payload.decode(
                        charset,
                        errors="replace"
                    )

                    break

    else:

        payload = message.get_payload(decode=True)

        if payload:
            charset = message.get_content_charset() or "utf-8"
            body = payload.decode(charset, errors="replace")

    return body


# 5. Connect to Gmail using IMAP and XOAUTH2
def connect_gmail(creds, email_address):

    mail = imaplib.IMAP4_SSL(
        IMAP_SERVER,
        IMAP_PORT
    )

    auth_string = (
        f"user={email_address}\x01"
        f"auth=Bearer {creds.token}\x01\x01"
    )

    mail.authenticate(
        "XOAUTH2",
        lambda challenge: auth_string.encode("utf-8")
    )

    print("\nGmail IMAP connection successful!")

    return mail


# 6. Fetch latest five emails
def fetch_emails(mail):

    status, data = mail.select("INBOX", readonly=True)

    if status != "OK":
        print("Could not open inbox.")
        return

    status, messages = mail.search(None, "ALL")

    if status != "OK":
        print("Could not retrieve emails.")
        return

    email_ids = messages[0].split()

    if not email_ids:
        print("No emails found.")
        return

    latest_emails = email_ids[-5:]

    print("\n========== LATEST EMAILS ==========")

    for email_id in reversed(latest_emails):

        status, msg_data = mail.fetch(
            email_id,
            "(BODY.PEEK[])"
        )

        if status != "OK":
            continue

        for response in msg_data:

            if isinstance(response, tuple):

                msg = email.message_from_bytes(response[1])

                sender = decode_email_header(
                    msg.get("From")
                )

                subject = decode_email_header(
                    msg.get("Subject")
                )

                for response in msg_data:

                    if isinstance(response, tuple):

                        email_data = parse_email(response[1])
                        # Classify the email
                        classification = classify_email(
                                    email_data["subject"],
                                    email_data["body"]
                                )

                        print("CATEGORY:", classification["category"])
                        print("MATCH RATIO:", classification["confidence"])

                        print("\n-----------------------------")
                        print("SENDER:", email_data["sender"])
                        print("RECEIVER:", email_data["receiver"])
                        print("SUBJECT:", email_data["subject"])
                        print("DATE:", email_data["date"])

                        print("BODY:", email_data["body"][:500])

# 7. Main program
def main():

    print("AI EMAIL AUTOMATION SYSTEM")
    print("==========================")

    email_address = input(
        "Enter your Gmail address: "
    ).strip()

    try:

        creds = authenticate_gmail()

        mail = connect_gmail(
            creds,
            email_address
        )

        fetch_emails(mail)

        mail.logout()

    except Exception as e:

        print("\nError occurred:", str(e))


if __name__ == "__main__":
    main()
