import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class PhishingTool:
    def __init__(self, smtp_server, smtp_port, smtp_username, smtp_password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password

    def send_phishing_email(self, sender_email, recipient_email, subject, body, html_body=None):
        msg = MIMEMultipart("alternative")
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))
        if html_body:
            msg.attach(MIMEText(html_body, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
            server.quit()
            print(f"[+] Phishing email sent successfully to {recipient_email}")
            return True
        except Exception as e:
            print(f"[!!!] Failed to send email: {e}")
            return False

if __name__ == "__main__":
    # Example Usage (replace with your SMTP details and target information)
    # WARNING: Only use this tool for ethical hacking and authorized penetration testing.
    # Misuse can lead to severe legal consequences.
    
    # Configure your SMTP server details
    SMTP_SERVER = "your_smtp_server.com"  # e.g., smtp.gmail.com
    SMTP_PORT = 587  # or 465 for SSL
    SMTP_USERNAME = "your_email@example.com"
    SMTP_PASSWORD = "your_email_password"

    phishing_tool = PhishingTool(SMTP_SERVER, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD)

    # Email details
    SENDER_EMAIL = "support@legitcompany.com"
    RECIPIENT_EMAIL = "target@example.com"
    EMAIL_SUBJECT = "Urgent: Your Account Requires Immediate Verification"
    EMAIL_BODY = "Dear user,\n\nWe have detected unusual activity on your account. Please click the link below to verify your account immediately.\n\nhttp://malicious-login.com/verify\n\nSincerely,\nSecurity Team"
    HTML_EMAIL_BODY = """
    <html>
        <body>
            <p>Dear user,</p>
            <p>We have detected unusual activity on your account. Please click the link below to verify your account immediately.</p>
            <p><a href="http://malicious-login.com/verify">Verify Your Account Now</a></p>
            <p>Sincerely,</p>
            <p>Security Team</p>
        </body>
    </html>
    """

    phishing_tool.send_phishing_email(SENDER_EMAIL, RECIPIENT_EMAIL, EMAIL_SUBJECT, EMAIL_BODY, HTML_EMAIL_BODY)