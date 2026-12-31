# ADR 0008 – Signed deliveries

Accepted. Use exact JSON bytes and a signed Unix timestamp. The active key is selected by ID. Reject signatures outside a five-minute window. Rotate by replacing the active encrypted key in a single transaction. Sign each retry again. Keep the same delivery ID and body. Acknowledge identical duplicates with HTTP 200 and no additional side effects. See the receiver guide.
