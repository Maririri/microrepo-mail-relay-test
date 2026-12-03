"""Senders of a masked address: found again on their next message, or added on their first."""

from __future__ import annotations

from email.utils import parseaddr

from relay.addresses import make_reply_address
from relay.models import MaskedAddress, Owner, Sender
from relay.store import Store


def find_or_add_sender(store: Store, owner: Owner, masked: MaskedAddress, from_header: str) -> Sender:
    """The sender row for `from_header` writing to `masked`, added with a fresh reply address
    the first time this sender writes to this masked address."""
    display_name, address = parseaddr(from_header)
    existing = store.sender_for(masked.id, address)
    if existing is not None:
        return existing
    sender = Sender(
        id=store.next_id(),
        masked_address_id=masked.id,
        address=address.lower(),
        display_name=display_name,
        reply_address=make_reply_address(address, owner.reply_domain),
    )
    store.senders[sender.id] = sender
    return sender
