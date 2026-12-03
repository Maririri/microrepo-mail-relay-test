"""In-memory row store; the deployed relay backs the same calls with PostgreSQL."""

from __future__ import annotations

import itertools
from collections.abc import Iterator

from relay.models import DeliveryRecord, MaskedAddress, Owner, Sender


class Store:
    def __init__(self) -> None:
        self.owners: dict[int, Owner] = {}
        self.masked: dict[int, MaskedAddress] = {}
        self.senders: dict[int, Sender] = {}
        self.deliveries: list[DeliveryRecord] = []
        self._ids: Iterator[int] = itertools.count(1)

    def next_id(self) -> int:
        return next(self._ids)

    def masked_by_address(self, address: str) -> MaskedAddress | None:
        return next((m for m in self.masked.values() if m.address == address.lower()), None)

    def sender_for(self, masked_address_id: int, address: str) -> Sender | None:
        return next(
            (s for s in self.senders.values()
             if s.masked_address_id == masked_address_id and s.address == address.lower()),
            None,
        )

    def sender_by_reply_address(self, reply_address: str) -> Sender | None:
        return next((s for s in self.senders.values() if s.reply_address == reply_address.lower()), None)
