#!/usr/bin/env python3
"""
WhatsApp Sentinel - Monitors WhatsApp Web using Playwright and creates message files in the Inbox folder
"""

import os
import time
import json
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright
import re

class WhatsAppSentinel:
    def __init__(self, data_dir="whatsapp_data"):
        self.data_dir = data_dir
        self.vault_inbox_path = "AI_Employee_vault/Inbox"
        self.browser = None
        self.page = None
        
        # Create directories if they don't exist
        Path(self.data_dir).mkdir(parents=True, exist_ok=True)
        Path(self.vault_inbox_path).mkdir(parents=True, exist_ok=True)
        
        # Keywords to monitor
        self.keywords = [
            "urgent", "important", "meeting", "deadline", 
            "opportunity", "client", "revenue", "sales",
            "problem", "issue", "question", "follow up"
        ]
    
    def setup_browser(self):
        """Setup Playwright browser with saved authentication"""
        self.playwright = sync_playwright().start()
        
        # Use persistent context to save login state
        self.browser = self.playwright.chromium.launch_persistent_context(
            user_data_dir=self.data_dir,
            headless=False,  # Set to True if you don't want to see the browser
            viewport={'width': 1280, 'height': 800}
        )
        
        # Navigate to WhatsApp Web
        self.page = self.browser.new_page()
        self.page.goto("https://web.whatsapp.com/")
        
        # Wait for user to scan QR code if not already logged in
        print("Please scan the QR code on screen to log into WhatsApp Web...")
        self.page.wait_for_selector("div[data-testid='chat-list']", timeout=60000)
        print("WhatsApp Web loaded successfully!")
    
    def get_conversations(self):
        """Get list of conversations"""
        try:
            # Wait for chat list to load
            self.page.wait_for_selector("div[data-testid='chat-list'] div[data-testid='conversation']", timeout=10000)
            
            # Get all conversation elements
            conversations = self.page.query_selector_all("div[data-testid='conversation']")
            
            conversation_data = []
            for conv in conversations:
                try:
                    # Extract contact name
                    contact_elem = conv.query_selector("div[data-testid='cell-frame-title'] span")
                    contact_name = contact_elem.inner_text() if contact_elem else "Unknown Contact"
                    
                    # Extract last message preview
                    message_elem = conv.query_selector("div[data-testid='conversation-snippet-text'] span")
                    last_message = message_elem.inner_text() if message_elem else ""
                    
                    # Extract timestamp
                    time_elem = conv.query_selector("span[data-testid='time-container'] span")
                    timestamp = time_elem.inner_text() if time_elem else ""
                    
                    conversation_data.append({
                        'contact': contact_name,
                        'last_message': last_message,
                        'timestamp': timestamp,
                        'element': conv
                    })
                except Exception as e:
                    print(f"Error extracting conversation data: {e}")
                    continue
            
            return conversation_data
        except Exception as e:
            print(f"Error getting conversations: {e}")
            return []
    
    def monitor_keywords_in_conversation(self, contact_name):
        """Open a conversation and check for keyword matches"""
        try:
            # Click on the contact to open conversation
            contact_selector = f"span[title='{contact_name}']"
            self.page.click(contact_selector)
            
            # Wait for messages to load
            time.sleep(2)
            
            # Get all message bubbles
            message_elements = self.page.query_selector_all("div.message-in, div.message-out")
            
            matched_messages = []
            for msg_elem in message_elements:
                try:
                    # Extract message text
                    msg_text_elem = msg_elem.query_selector("span.selectable-text")
                    if msg_text_elem:
                        msg_text = msg_text_elem.inner_text()
                        
                        # Check for keyword matches (case insensitive)
                        matched_keywords = []
                        for keyword in self.keywords:
                            if re.search(r'\b' + re.escape(keyword) + r'\b', msg_text, re.IGNORECASE):
                                matched_keywords.append(keyword)
                        
                        if matched_keywords:
                            # Extract timestamp
                            time_elem = msg_elem.query_selector("span[data-testid='msg-time']")
                            msg_time = time_elem.inner_text() if time_elem else ""
                            
                            matched_messages.append({
                                'contact': contact_name,
                                'message': msg_text,
                                'keywords': matched_keywords,
                                'timestamp': msg_time,
                                'direction': 'incoming' if 'message-in' in msg_elem.get_attribute('class') else 'outgoing'
                            })
                except Exception as e:
                    print(f"Error processing message: {e}")
                    continue
            
            return matched_messages
        except Exception as e:
            print(f"Error monitoring conversation with {contact_name}: {e}")
            return []
    
    def create_whatsapp_md_file(self, matched_messages):
        """Create a markdown file for matched WhatsApp messages"""
        if not matched_messages:
            return None
        
        try:
            # Create markdown content
            md_content = f"""# WhatsApp Messages with Keyword Matches

**Retrieved at:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

"""
            
            for i, msg in enumerate(matched_messages, 1):
                md_content += f"""## Message {i}

**Contact:** {msg['contact']}
**Direction:** {msg['direction'].title()}
**Timestamp:** {msg['timestamp']}
**Keywords Found:** {', '.join(msg['keywords'])}

**Message:**
{msg['message']}

---

"""
            
            # Create filename with timestamp
            timestamp = int(datetime.now().timestamp())
            filename = f"WHATSAPP_MONITOR_{timestamp}.md"
            filepath = os.path.join(self.vault_inbox_path, filename)
            
            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(md_content)
            
            print(f"Created WhatsApp messages file: {filepath}")
            return filepath
        except Exception as e:
            print(f"Error creating WhatsApp markdown file: {e}")
            return None
    
    def scan_whatsapp_for_keywords(self):
        """Scan WhatsApp conversations for keyword matches"""
        print("Scanning WhatsApp for keyword matches...")
        
        try:
            # Get all conversations
            conversations = self.get_conversations()
            print(f"Found {len(conversations)} conversations")
            
            all_matched_messages = []
            
            # Check each conversation for keyword matches
            for conv in conversations[:5]:  # Limit to first 5 conversations to avoid too many clicks
                contact_name = conv['contact']
                print(f"Checking conversation with {contact_name}...")
                
                matched_msgs = self.monitor_keywords_in_conversation(contact_name)
                all_matched_messages.extend(matched_msgs)
                
                # Go back to chat list view
                self.page.goto("https://web.whatsapp.com/")
                time.sleep(2)
            
            # Create markdown file if any matches were found
            if all_matched_messages:
                file_path = self.create_whatsapp_md_file(all_matched_messages)
                print(f"Found {len(all_matched_messages)} messages with keyword matches")
                return len(all_matched_messages)
            else:
                print("No keyword matches found in conversations")
                return 0
                
        except Exception as e:
            print(f"Error scanning WhatsApp: {e}")
            return 0
    
    def start_monitoring(self, poll_interval=300):
        """Start continuously monitoring WhatsApp"""
        print("Starting WhatsApp Sentinel...")
        print(f"Polling interval: {poll_interval} seconds")
        print(f"Monitoring for keywords: {', '.join(self.keywords)}")
        
        # Setup browser
        self.setup_browser()
        
        try:
            while True:
                self.scan_whatsapp_for_keywords()
                print(f"Sleeping for {poll_interval} seconds...\n")
                time.sleep(poll_interval)
        except KeyboardInterrupt:
            print("\nWhatsApp Sentinel stopped by user.")
        finally:
            # Cleanup
            if self.browser:
                self.browser.close()
            if hasattr(self, 'playwright'):
                self.playwright.stop()


if __name__ == "__main__":
    sentinel = WhatsAppSentinel()
    sentinel.start_monitoring(poll_interval=300)  # Poll every 5 minutes