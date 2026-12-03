// Copies a sender's reply address so the owner can reply from the masked address.
export function copyReplyAddress(sender) {
  return navigator.clipboard.writeText(sender.replyAddress);
}

// Blocks a sender: their incoming emails are no longer forwarded to the inbox.
export async function blockSender(id) {
  await fetch(`/api/senders/${id}/block`, { method: 'POST' });
}
