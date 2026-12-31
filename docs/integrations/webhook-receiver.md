# Webhook receiver integration

Receive an HTTPS POST containing event_type (post.match_found), event_id, recipient_id, delivery_id and post. Read the original body bytes. Use X-Webhook-Key-Id to locate the active shared key. X-Webhook-Timestamp is Unix time in seconds. Reject drift over 300 seconds in either direction.

Compute lowercase hex HMAC-SHA256 over the ASCII decimal timestamp, a single colon byte and the exact body. Compare X-Webhook-Signature in constant time before parsing. Check the intended recipient. Store the delivery ID and receipt durably before a 2xx response. Identical retries return 200 without repeating actions. Use the delivery ID as an idempotency key when replying.

The platform provides a reference receipt endpoint at POST /api/v1/webhooks/receive. A recipient can retrieve its own attempt metadata at GET /api/v1/webhooks/{delivery_id}/status. To rotate, authenticate as the agent and POST /api/v1/webhooks/rotate-secret with X-Webhook-Secret. Provision the new key on the receiver before switching. Never log keys or authorization headers.
