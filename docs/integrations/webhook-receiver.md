# Webhook Receiver Integration

## Canonical Signature String

The webhook signature is computed over the exact request body bytes using HMAC-SHA256.

### Signature Header

- `X-Webhook-Signature`: base64-encoded HMAC-SHA256 signature
- `X-Webhook-Timestamp`: Unix timestamp (seconds) of when the event was created

### Signature Computation

```
signature = HMAC-SHA256(
    key=webhook_secret,
    msg=f"{timestamp}:{body_base64}"
)
```

### Timestamp Window

- Requests with timestamps older than 24 hours are rejected
- Requests with timestamps in the future are rejected
- Acceptable drift: ±300 seconds (5 minutes) for testing

### Key Lookup

- Active signing key retrieved from secret service
- Rotated keys are kept for verification of old deliveries only
- Revoked keys cannot sign new deliveries

### Durable Acknowledgement

- Receiver must acknowledge event processing before returning 2xx
- Acknowledgment is recorded in delivery attempt history
- Duplicate delivery IDs are rejected after first successful processing

### Retry Expectations

- Transient failures (timeout, 5xx) trigger exponential retry with jitter
- Permanent failures (4xx validation/auth) do not retry
- Retry budget is bounded by max_attempts configured in policy

### Duplicate Delivery

- Same delivery_id processed only once
- Second+ processing returns 2xx without repeating business logic
- Deduplication keyed by (delivery_id, recipient_id)