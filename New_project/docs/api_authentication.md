# CloudSync Pro API Authentication Guide

## Overview
CloudSync Pro uses OAuth 2.0 with JWT bearer tokens for API authentication. All API requests must include a valid access token in the Authorization header.

## Authentication Flow
1. Register your application in the Developer Console
2. Obtain client_id and client_secret
3. Request an access token via POST /oauth/token
4. Include token in requests: `Authorization: Bearer <access_token>`

## Common Error Codes
- **AUTH-401**: Invalid or expired token. Re-authenticate using refresh token or re-request access token.
- **AUTH-403**: Insufficient scopes. Verify your app has required permissions.
- **AUTH-429**: Rate limit exceeded. Default limit is 1000 requests/minute per API key.

## Token Configuration
- Access tokens expire after 3600 seconds (1 hour)
- Refresh tokens expire after 30 days
- Use the `grant_type=refresh_token` flow to obtain new access tokens

## Troubleshooting Authentication Failures
1. Verify client_id and client_secret are correct
2. Check token expiration: decode JWT at jwt.io to inspect `exp` claim
3. Ensure clock sync on your server (NTP) — skew > 5 minutes causes AUTH-401
4. Review API gateway logs in Developer Console > Logs > Authentication

## API Endpoint
```
POST https://api.cloudsyncpro.com/v2/oauth/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&client_id=YOUR_ID&client_secret=YOUR_SECRET
```
