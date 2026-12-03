"""The addresses the relay mints: a sender's reply address and the return paths that carry
bounces back to the relay."""

from __future__ import annotations

import enum
import hashlib
import hmac
import secrets

RETURN_PATH_DOMAIN = "bounces.relaybox.example"
_SIGNING_KEY = b"relaybox-return-path"


class ReturnPathKind(enum.Enum):
    """Which leg of a conversation a return path belongs to, so a bounce can be told apart."""

    FORWARD_BOUNCE = "f"  # we forwarded a sender's mail to the owner's inbox and it bounced
    REPLY_BOUNCE = "r"  # we sent the owner's reply on to the sender and it bounced


def make_reply_address(sender_address: str, reply_domain: str) -> str:
    """The address that stands in for `sender_address` in the From header of forwarded mail.

    The local part keeps a readable form of the sender's address and a random suffix, so two
    masked addresses never share one reply address for the same sender."""
    readable = sender_address.lower().replace("@", "_at_").replace(".", "_")[:40]
    return f"{readable}_{secrets.token_hex(4)}@{reply_domain}"


def make_return_path(kind: ReturnPathKind, delivery_id: int) -> str:
    """The envelope sender (Return-Path) of a message the relay sends on.

    It names the delivery record and the leg, signed so a forged bounce cannot mark a delivery
    bounced."""
    payload = f"{kind.value}{delivery_id}"
    sig = hmac.new(_SIGNING_KEY, payload.encode(), hashlib.sha256).hexdigest()[:10]
    return f"rp_{payload}_{sig}@{RETURN_PATH_DOMAIN}"


def parse_return_path(address: str) -> tuple[ReturnPathKind, int] | None:
    local = address.split("@", 1)[0]
    if not local.startswith("rp_"):
        return None
    try:
        payload, sig = local[3:].rsplit("_", 1)
    except ValueError:
        return None
    expected = hmac.new(_SIGNING_KEY, payload.encode(), hashlib.sha256).hexdigest()[:10]
    if not hmac.compare_digest(sig, expected):
        return None
    return ReturnPathKind(payload[0]), int(payload[1:])
