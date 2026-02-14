#!/usr/bin/env python3
"""
AI Employee Task Watcher
Monitors Gmail and file system for new tasks
Places them in the Inbox directory for processing
"""

import os
import time
import json
from datetime import datetime
import imaplib
import email
from email.mime.text import MIMEText
import shutil
import logging
from pathlib import Path

# Get the project root directory (one level up from scripts)
PROJECT_ROOT = Path(__file__).parent.parent

# Configure logging
logging.basicConfig(
    filename=PROJECT_ROOT / 'Logs' / 'watcher.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class TaskWatcher:
    def __init__(self):
        self.inbox_dir = PROJECT_ROOT / "Inbox"
        self.email_host = os.getenv("EMAIL_HOST", "imap.gmail.com")
        self.email_user = os.getenv("EMAIL_USER")
        self.email_password = os.getenv("EMAIL_PASSWORD")
        self.monitor_interval = int(os.getenv("MONITOR_INTERVAL", "30"))  # seconds

        # Create directories if they don't exist
        os.makedirs(self.inbox_dir, exist_ok=True)
        os.makedirs(PROJECT_ROOT / "Logs", exist_ok=True)

    def monitor_email(self):
        """Monitor email account for new messages that may contain tasks"""
        if not self.email_user or not self.email_password:
            logging.warning("Email credentials not configured, skipping email monitoring")
            return []

        try:
            mail = imaplib.IMAP4_SSL(self.email_host)
            mail.login(self.email_user, self.email_password)
            mail.select('inbox')

            # Search for unread emails
            status, messages = mail.search(None, 'UNSEEN')
            email_ids = messages[0].split()

            new_tasks = []
            for email_id in email_ids:
                status, msg_data = mail.fetch(email_id, '(RFC822)')

                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])

                        # Check if email contains task indicators
                        subject = msg['Subject']
                        sender = msg['From']

                        # Look for keywords that indicate a task
                        task_keywords = ['task', 'action', 'please', 'need', 'urgent', 'asap']
                        email_content = ""

                        if msg.is_multipart():
                            for part in msg.walk():
                                if part.get_content_type() == "text/plain":
                                    email_content = part.get_payload(decode=True).decode()
                                    break
                        else:
                            email_content = msg.get_payload(decode=True).decode()

                        # Create task if keywords found
                        if any(keyword.lower() in email_content.lower() for keyword in task_keywords):
                            task_id = f"email_task_{int(time.time())}_{email_id.decode()}"
                            task_data = {
                                "id": task_id,
                                "type": "email_response",
                                "priority": "normal",
                                "source": f"email:{sender}",
                                "subject": subject,
                                "content": email_content,
                                "created_at": datetime.now().isoformat(),
                                "status": "pending"
                            }

                            # Save task to Inbox
                            task_filename = f"{task_id}.json"
                            task_path = os.path.join(self.inbox_dir, task_filename)

                            with open(task_path, 'w') as f:
                                json.dump(task_data, f, indent=2)

                            new_tasks.append(task_path)
                            logging.info(f"Created task from email: {task_filename}")

            mail.close()
            mail.logout()
            return new_tasks

        except Exception as e:
            logging.error(f"Error monitoring email: {str(e)}")
            return []

    def monitor_folder(self, watch_folder="./watch_folder"):
        """Monitor a specific folder for new task files"""
        if not os.path.exists(watch_folder):
            return []

        new_tasks = []
        for filename in os.listdir(watch_folder):
            if filename.endswith(('.json', '.txt', '.md')):
                source_path = os.path.join(watch_folder, filename)
                dest_path = os.path.join(self.inbox_dir, filename)

                # Move file to Inbox
                shutil.move(source_path, dest_path)
                new_tasks.append(dest_path)
                logging.info(f"Moved task file to Inbox: {filename}")

        return new_tasks

    def run(self):
        """Main monitoring loop"""
        logging.info("Starting Task Watcher...")

        while True:
            try:
                # Monitor email
                email_tasks = self.monitor_email()

                # Monitor folder
                folder_tasks = self.monitor_folder()

                total_new = len(email_tasks) + len(folder_tasks)
                if total_new > 0:
                    logging.info(f"Found {total_new} new tasks")

                # Move to Needs_Action directory
                for task_file in email_tasks + folder_tasks:
                    # Move to Needs_Action for processing
                    filename = os.path.basename(task_file)
                    dest_path = os.path.join("Needs_Action", filename)
                    shutil.move(task_file, dest_path)
                    logging.info(f"Moved {filename} to Needs_Action for processing")

                time.sleep(self.monitor_interval)

            except KeyboardInterrupt:
                logging.info("Watcher stopped by user")
                break
            except Exception as e:
                logging.error(f"Error in watcher loop: {str(e)}")
                time.sleep(self.monitor_interval)

if __name__ == "__main__":
    watcher = TaskWatcher()
    watcher.run()