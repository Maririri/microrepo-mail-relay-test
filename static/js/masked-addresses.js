// Pauses or resumes forwarding for a masked address.
export async function setForwarding(id, enabled) {
  await fetch(`/api/masked/${id}`, { method: 'PATCH', body: JSON.stringify({ enabled }) });
}
