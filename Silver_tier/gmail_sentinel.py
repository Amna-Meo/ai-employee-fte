#!/usr/bin/env python3
"""
Gmail Sentinel - Monitors Gmail inbox and creates EMAIL_ID.md files in the Inbox folder
"""

import os
import time
import json
from datetime import datetime
from pathlib import Path
import base64
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from email.mime.text import MIMEText
import email.utils

# Scopes for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

class GmailSentinel:
    def __init__(self, credentials_file="credentials.json", token_file="token.pickle"):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.vault_inbox_path = "AI_Employee_vault/Inbox"
        self.service = None
        
        # Create inbox directory if it doesn't exist
        Path(self.vault_inbox_path).mkdir(parents=True, exist_ok=True)
        
        # Authenticate with Gmail
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Gmail API"""
        creds = None
        
        # Load existing token if available
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # If there are no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(self.token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        self.service = build('gmail', 'v1', credentials=creds)
    
    def get_recent_emails(self, max_results=10):
        """Get recent emails from Gmail inbox"""
        try:
            # Query for unread emails or emails from the last day
            query = "newer_than:1d"  # Gets emails from the last day
            
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            return messages
        except Exception as e:
            print(f"Error retrieving emails: {e}")
            return []
    
    def get_email_details(self, msg_id):
        """Get detailed information about a specific email"""
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()
            
            # Extract headers
            headers = {}
            for header in message['payload'].get('headers', []):
                name = header.get('name', '').lower()
                value = header.get('value', '')
                headers[name] = value
            
            # Extract body
            body = ""
            payload = message['payload']
            
            if 'parts' in payload:
                # Handle multipart emails
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain':
                        body_data = part['body']['data']
                        body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                        break
            else:
                # Handle simple text emails
                if 'body' in payload and 'data' in payload['body']:
                    body_data = payload['body']['data']
                    body = base64.urlsafe_b64decode(body_data).decode('utf-8')
            
            # Create email object
            email_obj = {
                'id': msg_id,
                'threadId': message.get('threadId'),
                'snippet': message.get('snippet', ''),
                'body': body,
                'headers': headers,
                'timestamp': datetime.utcnow().isoformat(),
                'labels': message.get('labelIds', []),
                'sizeEstimate': message.get('sizeEstimate', 0)
            }
            
            return email_obj
        except Exception as e:
            print(f"Error getting email details: {e}")
            return None
    
    def create_email_md_file(self, email_obj):
        """Create a markdown file for the email in the vault inbox"""
        try:
            # Extract relevant info
            subject = email_obj['headers'].get('subject', 'No Subject')
            sender = email_obj['headers'].get('from', 'Unknown Sender')
            date = email_obj['headers'].get('date', 'Unknown Date')
            body = email_obj['body']
            
            # Create markdown content
            md_content = f"""# Email from {sender}

**Subject:** {subject}

**Date:** {date}

**Email ID:** {email_obj['id']}

**Thread ID:** {email_obj['threadId']}

**Labels:** {', '.join(email_obj['labels'])}

---

## Body:

{body}

---

**Snippet:** {email_obj['snippet']}

**Size Estimate:** {email_obj['sizeEstimate']} bytes

**Retrieved at:** {email_obj['timestamp']}
"""
            
            # Create filename with timestamp and email ID
            timestamp = int(datetime.now().timestamp())
            filename = f"GMAIL_{timestamp}_{email_obj['id']}.md"
            filepath = os.path.join(self.vault_inbox_path, filename)
            
            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(md_content)
            
            print(f"Created email file: {filepath}")
            return filepath
        except Exception as e:
            print(f"Error creating email markdown file: {e}")
            return None
    
    def scan_and_process_emails(self):
        """Scan for new emails and create markdown files"""
        print("Scanning Gmail for new emails...")
        
        emails = self.get_recent_emails(max_results=10)
        processed_count = 0
        
        for email in emails:
            email_id = email['id']
            
            # Check if we already processed this email (by checking if file exists)
            existing_files = [f for f in os.listdir(self.vault_inbox_path) if email_id in f]
            
            if not existing_files:
                # Get full email details
                email_details = self.get_email_details(email_id)
                
                if email_details:
                    # Create markdown file
                    self.create_email_md_file(email_details)
                    processed_count += 1
            else:
                print(f"Email {email_id} already processed, skipping...")
        
        print(f"Processed {processed_count} new emails")
        return processed_count
    
    def start_monitoring(self, poll_interval=300):
        """Start continuously monitoring Gmail"""
        print("Starting Gmail Sentinel...")
        print(f"Polling interval: {poll_interval} seconds")
        
        try:
            while True:
                self.scan_and_process_emails()
                print(f"Sleeping for {poll_interval} seconds...\n")
                time.sleep(poll_interval)
        except KeyboardInterrupt:
            print("\nGmail Sentinel stopped by user.")


if __name__ == "__main__":
    sentinel = GmailSentinel()
    sentinel.start_monitoring(poll_interval=300)  # Poll every 5 minutes