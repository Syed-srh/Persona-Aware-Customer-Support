# Account Security Best Practices

## Password Requirements
- Minimum 12 characters
- Must include uppercase, lowercase, number, and special character
- Cannot reuse last 5 passwords
- Passwords expire every 90 days for Enterprise accounts

## Two-Factor Authentication
Enable 2FA in Settings > Security > Two-Factor Authentication. Supported methods:
- Authenticator app (TOTP)
- SMS verification
- Hardware security keys (FIDO2/WebAuthn)

## Session Management
- Sessions expire after 8 hours of inactivity
- Maximum 5 concurrent sessions per account
- View and revoke active sessions in Settings > Security > Active Sessions

## Suspicious Activity
CloudSync Pro monitors for:
- Login from new geographic locations
- Multiple failed login attempts
- Unusual API usage patterns

You will receive email alerts for suspicious activity. Report unauthorized access immediately.

## API Key Security
- Rotate API keys every 90 days
- Never commit keys to version control
- Use environment variables or secret managers
- Assign minimum required scopes

## Data Encryption
- Data at rest: AES-256 encryption
- Data in transit: TLS 1.3
- Customer-managed encryption keys available on Enterprise plan
