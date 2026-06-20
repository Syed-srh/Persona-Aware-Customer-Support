"""Generate the required PDF knowledge base document."""

from pathlib import Path

from fpdf import FPDF

from src.config import DOCS_DIR


def generate_password_reset_pdf(output_path: Path | None = None) -> Path:
    output_path = output_path or DOCS_DIR / "password_reset_guide.pdf"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "CloudSync Pro - Password Reset Guide", ln=True)
    pdf.ln(5)

    sections = [
        (
            "Overview",
            "This guide covers password reset procedures for CloudSync Pro accounts. "
            "Users can reset passwords via the web portal, mobile app, or by contacting support.",
        ),
        (
            "Self-Service Password Reset",
            "1. Navigate to https://app.cloudsyncpro.com/forgot-password\n"
            "2. Enter your registered email address\n"
            "3. Check your inbox for a reset link (valid for 24 hours)\n"
            "4. Click the link and create a new password meeting complexity requirements\n"
            "5. Password must be at least 12 characters with uppercase, lowercase, number, and symbol",
        ),
        (
            "Account Lockout",
            "After 5 failed login attempts, accounts are locked for 30 minutes. "
            "During lockout, password reset emails will not be processed. "
            "Wait 30 minutes or contact support to manually unlock the account.",
        ),
        (
            "SSO Users",
            "If your organization uses SAML SSO, password resets must be performed through "
            "your identity provider (Okta, Azure AD, Google Workspace). "
            "The CloudSync Pro reset flow does not apply to SSO-authenticated accounts.",
        ),
        (
            "Troubleshooting",
            "Reset email not received: Check spam folder, verify email on file, whitelist "
            "noreply@cloudsyncpro.com. Link expired: Request a new reset link. "
            "Error AUTH-401 during reset: Clear browser cache and cookies, try incognito mode.",
        ),
        (
            "API Authentication After Reset",
            "After resetting your password, existing API tokens remain valid unless you "
            "revoke them manually. OAuth refresh tokens are invalidated on password change "
            "for security. Re-authenticate API clients using the /oauth/token endpoint.",
        ),
    ]

    pdf.set_font("Helvetica", size=11)
    for title, body in sections:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, title, ln=True)
        pdf.set_font("Helvetica", size=11)
        pdf.multi_cell(0, 6, body)
        pdf.ln(3)

    pdf.output(str(output_path))
    return output_path


if __name__ == "__main__":
    path = generate_password_reset_pdf()
    print(f"Generated: {path}")
