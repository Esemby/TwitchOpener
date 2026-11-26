#!/usr/bin/env python3
"""Print the first word of each unread email subject in a Gmail label."""

import imaplib
import os
import sys
from email import policy
from email.header import decode_header, make_header
from email.parser import BytesParser


def log(message: str) -> None:
    """Write a status line to stderr."""
    print(message, file=sys.stderr, flush=True)


def decode_subject(raw_subject: str) -> str:
    """Decode an RFC 2047 encoded subject into plain text."""
    return str(make_header(decode_header(raw_subject))).strip()


def connect(user: str, password: str) -> imaplib.IMAP4_SSL:
    """Open an authenticated IMAP connection to Gmail."""
    mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    mail.login(user, password)
    return mail


def unread_ids(mail: imaplib.IMAP4_SSL, label: str) -> list[bytes]:
    """Select the label and return the ids of its unread messages."""
    status, data = mail.select(f'"{label}"')
    if status != "OK":
        raise RuntimeError(f"Could not select label '{label}': {data}")
    log(f"[INFO] Opened label '{label}' — {data[0].decode()} message(s) total.")
    status, result = mail.search(None, "UNSEEN")
    if status != "OK":
        raise RuntimeError("SEARCH command failed")
    return result[0].split() if result and result[0] else []


def subject_for(mail: imaplib.IMAP4_SSL, msg_id: bytes) -> str:
    """Fetch one message subject without marking the message as read."""
    _, data = mail.fetch(msg_id, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
    message = BytesParser(policy=policy.default).parsebytes(data[0][1])
    return decode_subject(str(message.get("Subject", "")))


def channel_from(subject: str) -> str:
    """Return the channel name carried as the first subject word."""
    return subject.split()[0].lower().strip()


def main() -> None:
    """Print channels for unread mail and optionally mark it as read."""
    user = os.environ["GMAIL_USER"]
    password = os.environ["GMAIL_APP_PASSWORD"]
    label = os.environ["GMAIL_LABEL"].strip()
    mark_read = os.environ.get("MARK_AS_READ", "false").lower() == "true"
    mail = connect(user, password)
    ids = unread_ids(mail, label)
    log(f"[INFO] Found {len(ids)} unread message(s).")
    for msg_id in ids:
        subject = subject_for(mail, msg_id)
        if not subject:
            log(f"[WARN] Empty subject on message {msg_id.decode()}. Skipping.")
            continue
        channel = channel_from(subject)
        log(f"[INFO] Subject : '{subject}'")
        log(f"[INFO] Channel : '{channel}'")
        print(channel, flush=True)
        if mark_read:
            mail.store(msg_id, "+FLAGS", "\\Seen")
            log(f"[INFO] Message {msg_id.decode()} marked as read.")
    mail.logout()


if __name__ == "__main__":
    try:
        main()
    except KeyError as error:
        log(f"[ERROR] Missing config value: {error.args[0]}")
        sys.exit(1)
    except Exception as error:
        log(f"[ERROR] {error}")
        sys.exit(1)
