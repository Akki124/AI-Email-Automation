
import email
from email.header import decode_header


# Decode email headers
def decode_header_value(value):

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


# Extract email body
def extract_body(message):

    body = ""

    if message.is_multipart():

        for part in message.walk():

            content_type = part.get_content_type()
            disposition = str(
                part.get("Content-Disposition", "")
            ).lower()

            if (
                content_type == "text/plain"
                and "attachment" not in disposition
            ):

                payload = part.get_payload(decode=True)

                if payload:

                    charset = (
                        part.get_content_charset() or "utf-8"
                    )

                    body = payload.decode(
                        charset,
                        errors="replace"
                    )

                    break

    else:

        payload = message.get_payload(decode=True)

        if payload:

            charset = (
                message.get_content_charset() or "utf-8"
            )

            body = payload.decode(
                charset,
                errors="replace"
            )

    return body.strip()


# Process complete email
def parse_email(raw_email):

    message = email.message_from_bytes(raw_email)

    email_data = {

        "sender": decode_header_value(
            message.get("From")
        ),

        "receiver": decode_header_value(
            message.get("To")
        ),

        "subject": decode_header_value(
            message.get("Subject")
        ),

        "date": message.get("Date", ""),

        "body": extract_body(message)

    }

    return email_data
