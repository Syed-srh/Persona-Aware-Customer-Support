# SSO Configuration Guide

## Supported Identity Providers
- Okta
- Azure Active Directory
- Google Workspace
- OneLogin
- Custom SAML 2.0 providers

## SAML Configuration Steps
1. Navigate to Admin Console > Security > SSO
2. Select your identity provider
3. Download CloudSync Pro SP metadata XML
4. Upload IdP metadata or enter SSO URL and certificate
5. Configure attribute mapping (email, firstName, lastName)
6. Test SSO connection before enforcing

## Attribute Mapping
Required SAML attributes:
- `email` → user email (required)
- `firstName` → given name
- `lastName` → family name
- `groups` → team assignment (optional)

## Just-In-Time Provisioning
When enabled, new users are automatically created on first SSO login. Default role is Viewer. Admins can configure default team assignment.

## Troubleshooting SSO
- **SAML Error 500**: Certificate mismatch — re-upload IdP certificate
- **User not provisioned**: Verify email attribute mapping
- **Redirect loop**: Check ACS URL matches SP metadata exactly
- **Clock skew**: Ensure IdP and SP clocks are synchronized

## Enforcing SSO
Once configured and tested, enable "Require SSO" to disable password login for all users in the organization.
