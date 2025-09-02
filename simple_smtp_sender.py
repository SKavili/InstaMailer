import os
import time
import logging
import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from datetime import datetime
from typing import List, Dict
import csv

# For Microsoft Graph sender
import msal
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SimpleSMTPSender:
    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str, use_ssl: bool = True):
        """
        Initialize SMTP sender.
        
        Args:
            smtp_server: SMTP server address (e.g., 'smtp.gmail.com')
            smtp_port: SMTP port (e.g., 465 for SSL, 587 for TLS)
            username: Your email username
            password: Your email password or app password
            use_ssl: Use SSL (True) or TLS (False)
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.use_ssl = use_ssl

    def send_email(self, to_email: str, subject: str, body: str, is_html: bool = True, from_name: str = "") -> bool:
        """
        Send a single email.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body content
            is_html: True if body is HTML, False if plain text
            from_name: Display name for sender (optional)
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg["From"] = formataddr((from_name or self.username, self.username))
            msg["To"] = to_email
            msg["Subject"] = subject

            # Attach body
            content_type = "html" if is_html else "plain"
            msg.attach(MIMEText(body, content_type, 'utf-8'))

            # Send email
            if self.use_ssl:
                with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                    server.login(self.username, self.password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.username, self.password)
                    server.send_message(msg)

            logger.info(f"✅ Email sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to send email to {to_email}: {e}")
            return False

    def send_campaign(self, recipients: List[Dict], subject_template: str, body_template: str, 
                      delay_seconds: float = 1.0) -> List[Dict]:
        """
        Send emails to multiple recipients.
        
        Args:
            recipients: List of dictionaries with recipient data
            subject_template: Subject template (use {field_name} for placeholders)
            body_template: Body template (use {field_name} for placeholders)
            delay_seconds: Delay between emails
            
        Returns:
            List of results for each email
        """
        results = []
        total_emails = len(recipients)
        
        logger.info(f"Starting email campaign: {total_emails} recipients")

        for index, recipient in enumerate(recipients):
            try:
                # Replace placeholders in templates
                subject = subject_template.format(**recipient)
                body = body_template.format(**recipient)

                # Send email
                success = self.send_email(
                    to_email=recipient['email'],
                    subject=subject,
                    body=body,
                    is_html=True,
                    from_name=recipient.get('from_name', '')
                )

                # Record result
                result = {
                    "email": recipient['email'],
                    "status": "SUCCESS" if success else "FAILED",
                    "timestamp": datetime.now().isoformat(),
                    "subject": subject
                }
                results.append(result)

                # Progress logging
                if (index + 1) % 10 == 0:
                    success_count = sum(1 for r in results if r["status"] == "SUCCESS")
                    logger.info(f"Progress: {index + 1}/{total_emails} emails sent, {success_count} successful")

                # Rate limiting
                if index < total_emails - 1 and delay_seconds > 0:
                    time.sleep(delay_seconds)

            except Exception as e:
                results.append({
                    "email": recipient.get('email', 'UNKNOWN'),
                    "status": "ERROR",
                    "timestamp": datetime.now().isoformat(),
                    "subject": "ERROR",
                    "error": str(e)
                })

        # Campaign summary
        success_count = sum(1 for r in results if r["status"] == "SUCCESS")
        logger.info(f"Campaign completed: {success_count}/{total_emails} emails sent successfully")
        
        return results

    def load_recipients_from_excel(self, excel_file: str, required_columns: List[str] = None) -> List[Dict]:
        """
        Load recipients from Excel file.
        
        Args:
            excel_file: Path to Excel file
            required_columns: List of required column names
            
        Returns:
            List of dictionaries with recipient data
        """
        if required_columns is None:
            required_columns = ["email", "first_name", "last_name"]

        try:
            df = pd.read_excel(excel_file)
            
            # Check required columns
            missing = [col for col in required_columns if col not in df.columns]
            if missing:
                raise ValueError(f"Missing required columns: {missing}")

            # Convert to list of dictionaries
            recipients = df.to_dict('records')
            
            # Clean data
            for recipient in recipients:
                for key, value in recipient.items():
                    if isinstance(value, str):
                        recipient[key] = value.strip()
                    elif pd.isna(value):
                        recipient[key] = ""

            logger.info(f"Loaded {len(recipients)} recipients from {excel_file}")
            return recipients

        except Exception as e:
            logger.error(f"Error loading Excel file: {e}")
            raise

    def save_results_to_csv(self, results: List[Dict], filename: str):
        """Save campaign results to CSV file."""
        try:
            if not results:
                logger.warning("No results to save")
                return

            # Get all field names
            fieldnames = set()
            for result in results:
                fieldnames.update(result.keys())
            
            fieldnames = sorted(list(fieldnames))

            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for result in results:
                    # Ensure all fields are present
                    row = {field: result.get(field, "") for field in fieldnames}
                    writer.writerow(row)

            logger.info(f"Results saved to {filename}")

        except Exception as e:
            logger.error(f"Error saving results: {e}")

class GraphEmailSender:
    """Send emails using Microsoft Graph (client credentials)."""
    def __init__(self, client_id: str, client_secret: str, tenant_id: str, sender: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant_id = tenant_id
        self.sender = sender
        self.authority = f"https://login.microsoftonline.com/{tenant_id}"
        self.scope = ["https://graph.microsoft.com/.default"]
        self.endpoint = f"https://graph.microsoft.com/v1.0/users/{sender}/sendMail"
        self.app = msal.ConfidentialClientApplication(
            client_id=self.client_id,
            authority=self.authority,
            client_credential=self.client_secret
        )

    def _get_token(self) -> str:
        result = self.app.acquire_token_for_client(scopes=self.scope)
        if "access_token" not in result:
            raise RuntimeError(result.get("error_description", "Failed to acquire token"))
        return result["access_token"]

    def send_email(self, to_email: str, subject: str, body_html: str) -> bool:
        try:
            token = self._get_token()
            email_msg = {
                "message": {
                    "subject": subject,
                    "body": {"contentType": "HTML", "content": body_html},
                    "toRecipients": [{"emailAddress": {"address": to_email}}]
                }
            }
            response = requests.post(
                self.endpoint,
                headers={"Authorization": f"Bearer {token}"},
                json=email_msg,
                timeout=30
            )
            if response.status_code == 202:
                logger.info(f"✅ Email sent to {to_email}")
                return True
            logger.error(f"❌ Failed to send to {to_email}: {response.status_code} {response.text}")
            return False
        except Exception as e:
            logger.error(f"❌ Error sending to {to_email}: {e}")
            return False

    def send_campaign(self, recipients: List[Dict], subject_template: str, body_template: str,
                      delay_seconds: float = 1.0) -> List[Dict]:
        results = []
        logger.info(f"Starting email campaign (Graph): {len(recipients)} recipients")
        for recipient in recipients:
            try:
                subject = subject_template.format(**recipient)
                body = body_template.format(**recipient)
                success = self.send_email(recipient['email'], subject, body)
                results.append({'email': recipient['email'], 'status': 'SUCCESS' if success else 'FAILED', 'timestamp': datetime.now().isoformat()})
                time.sleep(delay_seconds)
            except Exception as e:
                logger.error(f"Error processing recipient {recipient}: {e}")
                results.append({'email': recipient.get('email', ''), 'status': 'FAILED', 'timestamp': datetime.now().isoformat()})
        logger.info(f"Campaign completed: {sum(1 for r in results if r['status']=='SUCCESS')}/{len(recipients)} emails sent successfully")
        return results


def main():
    """Example usage of the SimpleSMTPSender."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Send emails via SMTP")
    parser.add_argument("--smtp-server", required=True, help="SMTP server (e.g., smtp.gmail.com)")
    parser.add_argument("--smtp-port", type=int, required=True, help="SMTP port (e.g., 465 for SSL, 587 for TLS)")
    parser.add_argument("--username", required=True, help="Your email username")
    parser.add_argument("--password", required=True, help="Your email password or app password")
    parser.add_argument("--use-ssl", action="store_true", help="Use SSL (default: True)")
    parser.add_argument("--excel-file", required=True, help="Excel file with recipients")
    parser.add_argument("--subject", required=True, help="Email subject (use {field_name} for placeholders)")
    parser.add_argument("--body-file", required=True, help="HTML body template file")
    parser.add_argument("--delay", type=float, default=1.0, help="Delay between emails (seconds)")
    parser.add_argument("--output", default="email_results.csv", help="Output CSV file for results")
    
    args = parser.parse_args()

    try:
        # Initialize sender
        sender = SimpleSMTPSender(
            smtp_server=args.smtp_server,
            smtp_port=args.smtp_port,
            username=args.username,
            password=args.password,
            use_ssl=args.use_ssl
        )

        # Load recipients
        recipients = sender.load_recipients_from_excel(args.excel_file)

        # Load body template
        with open(args.body_file, "r", encoding="utf-8") as f:
            body_template = f.read()

        # Send campaign
        results = sender.send_campaign(
            recipients=recipients,
            subject_template=args.subject,
            body_template=body_template,
            delay_seconds=args.delay
        )

        # Save results
        sender.save_results_to_csv(results, args.output)
        
        # Show summary
        success_count = sum(1 for r in results if r["status"] == "SUCCESS")
        total_count = len(results)
        print(f"✅ Campaign completed: {success_count}/{total_count} emails sent successfully")
        print(f"📁 Results saved to {args.output}")

    except Exception as e:
        logger.error(f"Campaign failed: {e}")
        print(f"❌ Campaign failed: {e}")


if __name__ == "__main__":
    main()

