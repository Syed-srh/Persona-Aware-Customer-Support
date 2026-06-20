# Two-Factor Authentication Setup

## Enabling 2FA
1. Sign in to CloudSync Pro web app
2. Navigate to Settings > Security > Two-Factor Authentication
3. Click "Enable Two-Factor Authentication"
4. Choose your preferred method
5. Follow setup wizard to complete enrollment

## Authenticator App (Recommended)
1. Install Google Authenticator, Authy, or similar TOTP app
2. Scan the QR code displayed on screen
3. Enter the 6-digit code to verify
4. Save backup codes in a secure location

## SMS Verification
1. Enter your mobile phone number
2. Receive verification code via SMS
3. Enter code to confirm
4. Note: SMS is less secure than authenticator apps

## Hardware Security Keys
1. Insert FIDO2/WebAuthn compatible key (YubiKey, etc.)
2. Follow browser prompt to register key
3. Register at least one backup key

## Backup Codes
- 10 single-use backup codes generated during setup
- Each code can be used once if primary 2FA method is unavailable
- Regenerate codes at Settings > Security > Backup Codes
- Store codes securely (password manager recommended)

## Recovery
If you lose access to your 2FA method:
1. Use a backup code to sign in
2. Contact support with identity verification for account recovery
3. Recovery process takes 24-48 hours for security verification

## Enforcing 2FA (Admin)
Admins can require 2FA for all organization members:
Admin Console > Security > Require 2FA for all users
