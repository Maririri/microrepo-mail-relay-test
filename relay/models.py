"""Rows the relay keeps: owners, their masked addresses, the senders that wrote to them and one
delivery record per message."""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from datetime import datetime, timezone


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Owner:
    id: int
    name: str
    inbox: str  # the real address mail is forwarded to
    reply_domain: str = "reply.relaybox.example"


@dataclass
class MaskedAddress:
    """An address the owner hands out in place of their inbox."""

    id: int
    owner_id: int
    address: str
    enabled: bool = True
    note: str = ""


@dataclass
class Sender:
    """Someone who wrote to a masked address. `reply_address` is the address the owner's inbox
    sees as the sender; mail sent to it goes back to `address` under the masked address."""

    id: int
    masked_address_id: int
    address: str
    display_name: str
    reply_address: str
    blocked: bool = False
    created_at: datetime = field(default_factory=_now)


class DeliveryOutcome(enum.Enum):
    FORWARDED = "forwarded"
    REPLIED = "replied"
    BOUNCED = "bounced"
    BLOCKED = "blocked"


@dataclass
class DeliveryRecord:
    """One message the relay handled, in either direction."""

    id: int
    sender_id: int
    masked_address_id: int
    outcome: DeliveryOutcome
    is_reply: bool
    message_id: str
    created_at: datetime = field(default_factory=_now)
