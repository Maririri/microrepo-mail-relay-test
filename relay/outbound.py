"""Hands finished messages to the SMTP relay host."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage

SMTP_HOST = "smtp-out.internal"
SMTP_PORT = 25


class Outbound:
    def __init__(self, host: str = SMTP_HOST, port: int = SMTP_PORT) -> None:
        self.host, self.port = host, port

    def send(self, msg: EmailMessage, envelope_from: str, envelope_to: str) -> None:
        with smtplib.SMTP(self.host, self.port) as smtp:
            smtp.send_message(msg, from_addr=envelope_from, to_addrs=[envelope_to])
