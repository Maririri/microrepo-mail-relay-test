// Filters the delivery log by outcome: forwarded, replied, bounced, blocked.
export function filterDeliveries(rows, outcome) {
  return rows.filter((r) => !outcome || r.outcome === outcome);
}

// Labels a bounce with its phase: forward phase (inbox refused) or reply phase (sender refused).
export function bouncePhase(row) {
  return row.isReply ? 'reply phase' : 'forward phase';
}
