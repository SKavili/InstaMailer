import os
import json
import time
import logging
import pandas as pd
import requests
import msal
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from jinja2 import Template
import csv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MicrosoftGraphEmailSender:
    def __init__(self, client_id: str, authority: str = "https://login.microsoftonline.com/common"):
        """
        Initialize the Microsoft Graph Email Sender.
        
        Args:
            client_id: Azure AD application client ID
            authority: Microsoft identity platform authority URL
        """
        self.client_id = client_id
        self.authority = authority
        self.app = msal.PublicClientApplication(
            client_id,
            authority=authority,
            token_cache=msal.SerializableTokenCache()
        )
        self.access_token = None
        self.token_cache_file = "token_cache.json"
        self._load_token_cache()
    
    def _load_token_cache(self):
        """Load token cache from disk if it exists."""
        if os.path.exists(self.token_cache_file):
            try:
                with open(self.token_cache_file, 'r') as f:
                    cache_data = json.load(f)
                    self.app.token_cache.deserialize(cache_data)
                    logger.info("Token cache loaded from disk")
            except Exception as e:
                logger.warning(f"Failed to load token cache: {e}")
    
    def _save_token_cache(self):
        """Save token cache to disk."""
        try:
            cache_data = self.app.token_cache.serialize()
            with open(self.token_cache_file, 'w') as f:
                json.dump(cache_data, f)
            logger.info("Token cache saved to disk")
        except Exception as e:
            logger.error(f"Failed to save token cache: {e}")
    
    def authenticate(self) -> bool:
        """
        Authenticate using device code flow.
        
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            # Check if we have a valid token in cache
            accounts = self.app.get_accounts()
            if accounts:
                result = self.app.acquire_token_silent(
                    ["Mail.Send", "offline_access"], 
                    account=accounts[0]
                )
                if result:
                    self.access_token = result['access_token']
                    self._save_token_cache()
                    logger.info("Token acquired silently from cache")
                    return True
            
            # Use device code flow for new authentication
            flow = self.app.initiate_device_flow(
                scopes=["Mail.Send", "offline_access"]
            )
            
            if "user_code" not in flow:
                logger.error("Failed to create device flow")
                return False
            
            print(f"\n{flow['message']}")
            print(f"User code: {flow['user_code']}")
            print(f"Verification URL: {flow['verification_uri']}")
            
            # Wait for user to complete authentication
            result = self.app.acquire_token_by_device_flow(flow)
            
            if "access_token" in result:
                self.access_token = result['access_token']
                self._save_token_cache()
                logger.info("Authentication successful")
                return True
            else:
                logger.error(f"Authentication failed: {result.get('error_description', 'Unknown error')}")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    def send_email(self, to_email: str, subject: str, html_body: str) -> Tuple[bool, str, str]:
        """
        Send an email using Microsoft Graph API.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_body: HTML email body
            
        Returns:
            Tuple of (success, message_id, error_message)
        """
        if not self.access_token:
            return False, "", "No access token available"
        
        url = "https://graph.microsoft.com/v1.0/me/sendMail"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        email_data = {
            "message": {
                "subject": subject,
                "body": {
                    "contentType": "HTML",
                    "content": html_body
                },
                "toRecipients": [
                    {
                        "emailAddress": {
                            "address": to_email
                        }
                    }
                ]
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=email_data)
            
            if response.status_code == 202:
                # Success - extract message ID from response headers or body
                message_id = response.headers.get('x-request-id', 'unknown')
                return True, message_id, ""
            else:
                error_msg = f"Graph API error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return False, "", error_msg
                
        except Exception as e:
            error_msg = f"Request error: {str(e)}"
            logger.error(error_msg)
            return False, "", error_msg
    
    def process_excel_file(self, excel_path: str) -> pd.DataFrame:
        """
        Read and validate Excel file.
        
        Args:
            excel_path: Path to Excel file
            
        Returns:
            DataFrame with validated data
        """
        try:
            df = pd.read_excel(excel_path)
            
            # Check required columns
            required_columns = ['email', 'first_name', 'last_name']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Clean and validate data
            df = df.dropna(subset=['email'])
            df['email'] = df['email'].str.strip()
            
            # Remove invalid emails
            df = df[df['email'].str.contains('@', na=False)]
            
            logger.info(f"Loaded {len(df)} valid recipients from Excel file")
            return df
            
        except Exception as e:
            logger.error(f"Error processing Excel file: {e}")
            raise
    
    def render_template(self, template_content: str, data: Dict) -> str:
        """
        Render Jinja2 template with recipient data.
        
        Args:
            template_content: Template string
            data: Data dictionary for template variables
            
        Returns:
            Rendered template string
        """
        try:
            template = Template(template_content)
            return template.render(**data)
        except Exception as e:
            logger.error(f"Template rendering error: {e}")
            raise
    
    def dry_run(self, df: pd.DataFrame, subject_template: str, body_template: str) -> List[Dict]:
        """
        Preview emails without sending (dry run).
        
        Args:
            df: DataFrame with recipient data
            subject_template: Subject line template
            body_template: Body template
            
        Returns:
            List of dictionaries with preview data
        """
        preview_data = []
        
        for _, row in df.iterrows():
            try:
                # Prepare data for template
                data = row.to_dict()
                
                # Render templates
                subject = self.render_template(subject_template, data)
                body = self.render_template(body_template, data)
                
                preview_data.append({
                    'email': row['email'],
                    'first_name': row['first_name'],
                    'last_name': row['last_name'],
                    'subject': subject,
                    'body_preview': body[:200] + "..." if len(body) > 200 else body
                })
                
            except Exception as e:
                logger.error(f"Error rendering template for {row['email']}: {e}")
                preview_data.append({
                    'email': row['email'],
                    'first_name': row['first_name'],
                    'last_name': row['last_name'],
                    'subject': 'ERROR',
                    'body_preview': f"Template error: {str(e)}"
                })
        
        return preview_data
    
    def send_campaign(self, df: pd.DataFrame, subject_template: str, body_template: str, 
                     dry_run: bool = False, delay_seconds: float = 1.0) -> List[Dict]:
        """
        Send email campaign to all recipients.
        
        Args:
            df: DataFrame with recipient data
            subject_template: Subject line template
            body_template: Body template
            dry_run: If True, don't actually send emails
            delay_seconds: Delay between sends
            
        Returns:
            List of dictionaries with send results
        """
        results = []
        timestamp = datetime.now().isoformat()
        
        for index, row in df.iterrows():
            try:
                # Prepare data for template
                data = row.to_dict()
                
                # Render templates
                subject = self.render_template(subject_template, data)
                body = self.render_template(body_template, data)
                
                if dry_run:
                    # Dry run - just log what would be sent
                    results.append({
                        'email': row['email'],
                        'status': 'DRY_RUN',
                        'message_id': 'N/A',
                        'error': '',
                        'timestamp': timestamp,
                        'subject': subject
                    })
                else:
                    # Actually send the email
                    success, message_id, error = self.send_email(row['email'], subject, body)
                    
                    results.append({
                        'email': row['email'],
                        'status': 'SUCCESS' if success else 'FAILED',
                        'message_id': message_id,
                        'error': error,
                        'timestamp': timestamp,
                        'subject': subject
                    })
                    
                    # Rate limiting
                    if index < len(df) - 1:  # Don't delay after last email
                        time.sleep(delay_seconds)
                
            except Exception as e:
                logger.error(f"Error processing {row['email']}: {e}")
                results.append({
                    'email': row['email'],
                    'status': 'ERROR',
                    'message_id': '',
                    'error': str(e),
                    'timestamp': timestamp,
                    'subject': 'ERROR'
                })
        
        return results
    
    def save_results_to_csv(self, results: List[Dict], filename: str):
        """
        Save campaign results to CSV file.
        
        Args:
            results: List of result dictionaries
            filename: Output CSV filename
        """
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['email', 'status', 'message_id', 'error', 'timestamp', 'subject']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for result in results:
                    writer.writerow(result)
            
            logger.info(f"Results saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving results to CSV: {e}")
            raise


def main():
    """Main CLI function for testing."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Send email campaign via Microsoft Graph API')
    parser.add_argument('--client-id', required=True, help='Azure AD application client ID')
    parser.add_argument('--excel-file', required=True, help='Path to Excel file with recipients')
    parser.add_argument('--subject-template', required=True, help='Email subject template')
    parser.add_argument('--body-template', required=True, help='Email body template file')
    parser.add_argument('--dry-run', action='store_true', help='Preview emails without sending')
    parser.add_argument('--output-csv', default='campaign_results.csv', help='Output CSV filename')
    
    args = parser.parse_args()
    
    # Initialize sender
    sender = MicrosoftGraphEmailSender(args.client_id)
    
    # Authenticate
    if not sender.authenticate():
        print("Authentication failed")
        return
    
    # Read Excel file
    try:
        df = sender.process_excel_file(args.excel_file)
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return
    
    # Read body template
    try:
        with open(args.body_template, 'r', encoding='utf-8') as f:
            body_template = f.read()
    except Exception as e:
        print(f"Error reading body template: {e}")
        return
    
    if args.dry_run:
        # Dry run
        preview_data = sender.dry_run(df, args.subject_template, body_template)
        print(f"\nDry run preview for {len(preview_data)} emails:")
        for item in preview_data[:3]:  # Show first 3
            print(f"\nTo: {item['email']}")
            print(f"Subject: {item['subject']}")
            print(f"Body: {item['body_preview']}")
        
        # Save preview to CSV
        sender.save_results_to_csv(preview_data, args.output_csv)
        print(f"\nPreview saved to {args.output_csv}")
        
    else:
        # Send campaign
        print(f"Sending campaign to {len(df)} recipients...")
        results = sender.send_campaign(df, args.subject_template, body_template)
        
        # Save results
        sender.save_results_to_csv(results, args.output_csv)
        
        # Print summary
        success_count = sum(1 for r in results if r['status'] == 'SUCCESS')
        failed_count = len(results) - success_count
        
        print(f"\nCampaign completed:")
        print(f"Success: {success_count}")
        print(f"Failed: {failed_count}")
        print(f"Results saved to {args.output_csv}")


if __name__ == "__main__":
    main()
