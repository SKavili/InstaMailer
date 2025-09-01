# Configuration file for Email Campaign Sender
# Copy this file to config.py and update with your values

# Azure AD Configuration
AZURE_CLIENT_ID = "your_client_id_here"
AZURE_AUTHORITY = "https://login.microsoftonline.com/common"

# Email Campaign Settings
DEFAULT_DELAY_SECONDS = 1.0
DEFAULT_COMPANY_NAME = "Mavensoft"

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FILE = "campaign_sender.log"

# Template Settings
DEFAULT_SUBJECT_TEMPLATE = "{{ company|default('Mavensoft') }} — Solving Pharma Manufacturing Pain Points with Dynamics 365 Business Central"
DEFAULT_BODY_TEMPLATE_PATH = "templates/email_body.html.j2"

# Rate Limiting
MIN_DELAY_SECONDS = 0.5
MAX_DELAY_SECONDS = 5.0

# File Paths
TOKEN_CACHE_FILE = "token_cache.json"
DEFAULT_OUTPUT_CSV = "campaign_results.csv"

# Microsoft Graph API Settings
GRAPH_API_VERSION = "v1.0"
GRAPH_SEND_MAIL_ENDPOINT = "https://graph.microsoft.com/v1.0/me/sendMail"

# Required Excel Columns
REQUIRED_COLUMNS = ["email", "first_name", "last_name"]

# Optional Excel Columns (can be used in templates)
OPTIONAL_COLUMNS = ["company", "title", "industry", "department", "location"]
