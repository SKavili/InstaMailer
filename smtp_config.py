# SMTP Configuration for Mavensoft Email Campaigns
# Update these settings with your actual email provider details

# Gmail Settings (Recommended)
GMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 465,
    "username": "mseshareddy537@gmail.com",  # Your Gmail
    "password": "hwyumwxbmpbgojiy",  # Your App Password
    "use_ssl": True,
    "from_name": "Sesha Reddy - Mavensoft Systems"
}

# Outlook/Hotmail Settings (Deprecated in UI; using Microsoft Graph instead)
OUTLOOK_CONFIG = {
    "smtp_server": "smtp-mail.outlook.com",
    "smtp_port": 587,
    "username": "rajini.b@mavensoft.com",
    "password": "your_password_here",
    "use_ssl": False,  # Uses TLS instead
    "from_name": "Rajini B. - Mavensoft Systems"
}

# Microsoft Graph (Passwordless via OAuth2 Client Credentials)
GRAPH_CONFIG = {
    "client_id": "ba413fec-403a-4cec-a63b-ccf51f9905cf",
    "client_secret": "9y98Q~LzGVfcEftxZt3wZNXGHlMjzYy9vj_K6cGy",
    "tenant_id": "1323ac65-e256-4321-82b3-4e3e7517a572",
    "sender": "sathish.chityala@mavensoft.com"
}

# Campaign Settings
CAMPAIGN_CONFIG = {
    "delay_seconds": 3.0,  # Delay between emails to avoid spam filters
    "max_emails_per_hour": 20,  # Maximum emails per hour
    "retry_attempts": 3,  # Number of retry attempts for failed emails
}

# Email Templates
TEMPLATE_PATHS = {
    "pharma_outreach": "pharma_outreach_template.html",
    "general_outreach": "example_template.html",
}

# Contact Lists
CONTACT_FILES = {
    "pharma_industry": "pharma_contacts.xlsx",
    "sample_contacts": "sample_recipients.xlsx",
}

# Example SMTP usage (legacy):
"""
from smtp_config import GMAIL_CONFIG
from simple_smtp_sender import SimpleSMTPSender

sender = SimpleSMTPSender(
    smtp_server=GMAIL_CONFIG["smtp_server"],
    smtp_port=GMAIL_CONFIG["smtp_port"],
    username=GMAIL_CONFIG["username"],
    password=GMAIL_CONFIG["password"],
    use_ssl=GMAIL_CONFIG["use_ssl"]
)
"""
