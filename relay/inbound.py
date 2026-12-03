"""Inbound SMTP: every message the relay's MX accepts comes through `InboundHandler.handle_message`,
which sends it down the forward leg (a sender writing to a masked address) or the reply leg (an
owner answering through a sender's reply address)."""

from __future__ import annotations

from email.message import EmailMessage

from relay.addresses import ReturnPathKind, make_return_path, parse_return_path
from relay.models import DeliveryOutcome, DeliveryRecord
from relay.outbound import Outbound
from relay.senders import find_or_add_sender
from relay.store import Store


class InboundHandler:
    def __init__(self, store: Store, outbound: Outbound) -> None:
        self.store = store
        self.outbound = outbound

    def handle_message(self, msg: EmailMessage, rcpt_to: str) -> DeliveryOutcome:
        """Entry point for one accepted message and one envelope recipient."""
        bounce = parse_return_path(rcpt_to)
        if bounce is not None:
            return self.record_bounce(*bounce)
        if self.store.sender_by_reply_address(rcpt_to) is not None:
            return self.route_reply(msg, rcpt_to)
        return self.forward_to_inbox(msg, rcpt_to)

    def forward_to_inbox(self, msg: EmailMessage, rcpt_to: str) -> DeliveryOutcome:
        """Forward leg: a sender wrote to a masked address; pass the message to the owner's inbox
        with the sender replaced by the sender's reply address."""
        masked = self.store.masked_by_address(rcpt_to)
        if masked is None or not masked.enabled:
            return DeliveryOutcome.BLOCKED
        owner = self.store.owners[masked.owner_id]
        sender = find_or_add_sender(self.store, owner, masked, msg["From"])
        if sender.blocked:
            return DeliveryOutcome.BLOCKED
        record = self._record(sender.id, masked.id, DeliveryOutcome.FORWARDED, False, msg)
        del msg["From"]
        msg["From"] = f'"{sender.display_name or sender.address}" <{sender.reply_address}>'
        msg["X-Relaybox-Masked"] = masked.address
        self.outbound.send(msg, make_return_path(ReturnPathKind.FORWARD_BOUNCE, record.id), owner.inbox)
        return record.outcome

    def route_reply(self, msg: EmailMessage, rcpt_to: str) -> DeliveryOutcome:
        """Reply leg: the owner answered a forwarded message; send it to the real sender from the
        masked address, so the sender never sees the owner's inbox."""
        sender = self.store.sender_by_reply_address(rcpt_to)
        assert sender is not None
        masked = self.store.masked[sender.masked_address_id]
        owner = self.store.owners[masked.owner_id]
        if msg["From"] and owner.inbox not in msg["From"]:
            return DeliveryOutcome.BLOCKED  # only the owner may reply through a reply address
        record = self._record(sender.id, masked.id, DeliveryOutcome.REPLIED, True, msg)
        del msg["From"]
        msg["From"] = masked.address
        self.outbound.send(msg, make_return_path(ReturnPathKind.REPLY_BOUNCE, record.id), sender.address)
        return record.outcome

    def record_bounce(self, kind: ReturnPathKind, delivery_id: int) -> DeliveryOutcome:
        record = next((d for d in self.store.deliveries if d.id == delivery_id), None)
        if record is not None:
            record.outcome = DeliveryOutcome.BOUNCED
        return DeliveryOutcome.BOUNCED

    def _record(self, sender_id: int, masked_id: int, outcome: DeliveryOutcome, is_reply: bool,
                msg: EmailMessage) -> DeliveryRecord:
        record = DeliveryRecord(self.store.next_id(), sender_id, masked_id, outcome, is_reply,
                                msg.get("Message-ID", ""))
        self.store.deliveries.append(record)
        return record
