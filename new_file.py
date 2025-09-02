import msal
import requests
 
# Azure AD App Registration details
CLIENT_ID = "ba413fec-403a-4cec-a63b-ccf51f9905cf"
CLIENT_SECRET = "9y98Q~LzGVfcEftxZt3wZNXGHlMjzYy9vj_K6cGy"
TENANT_ID = "1323ac65-e256-4321-82b3-4e3e7517a572"
 
# Sender (must be the mailbox in your org)
SENDER = "Seshareddy.m@mavensoft.com"
 
# Receiver
RECEIVER = "mksreddymseshareddy@gmail.com"
 
# Authority & Scope
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPE = ["https://graph.microsoft.com/.default"]
 
# Endpoint for sending mail as the user
ENDPOINT = f"https://graph.microsoft.com/v1.0/users/{SENDER}/sendMail"
 
# Initialize MSAL app
app = msal.ConfidentialClientApplication(
    CLIENT_ID,
    authority=AUTHORITY,
    client_credential=CLIENT_SECRET
)
 
# Get token
result = app.acquire_token_for_client(scopes=SCOPE)
 
if "access_token" in result:
    access_token = result["access_token"]
 
    # Email JSON payload
    email_msg = {
        "message": {
            "subject": "🚀 Test Email from Python",
            "body": {
                "contentType": "HTML",
                "content": "<h2>Hello!</h2><p>This is a <b>test email</b> sent using Python & Microsoft Graph API.</p>"
            },
            "toRecipients": [
                {"emailAddress": {"address": RECEIVER}}
            ]
        }
    }
 
    # Send request
    response = requests.post(
        ENDPOINT,
        headers={"Authorization": "Bearer " + access_token},
        json=email_msg
    )
 
    if response.status_code == 202:
        print("✅ Email sent successfully!")
    else:
        print("❌ Error:", response.status_code, response.text)
 
else:
    print("Failed to acquire token:", result.get("error_description"))