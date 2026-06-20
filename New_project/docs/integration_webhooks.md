# Webhook Integration Guide

## Overview
CloudSync Pro webhooks notify your application of events in real-time via HTTP POST requests.

## Supported Events
- file.uploaded
- file.deleted
- file.modified
- sync.completed
- sync.failed
- user.invited
- team.updated

## Configuration
1. Developer Console > Webhooks > Add Endpoint
2. Enter your HTTPS endpoint URL
3. Select events to subscribe to
4. Save and copy the signing secret

## Webhook Payload
```json
{
  "event": "file.uploaded",
  "timestamp": "2024-06-15T10:30:00Z",
  "data": {
    "file_id": "abc123",
    "name": "report.pdf",
    "size": 1048576
  }
}
```

## Signature Verification
Verify webhook authenticity using HMAC-SHA256:
```
signature = HMAC-SHA256(signing_secret, request_body)
```
Compare with `X-CloudSync-Signature` header.

## Retry Policy
Failed deliveries (non-2xx response) are retried with exponential backoff:
- Attempt 1: immediate
- Attempt 2: 1 minute
- Attempt 3: 5 minutes
- Attempt 4: 30 minutes
- Attempt 5: 2 hours

## Troubleshooting
- **Timeout errors**: Respond within 10 seconds; process asynchronously
- **Signature mismatch**: Ensure raw body is used for HMAC calculation
- **Missing events**: Check event subscription filters in Developer Console
