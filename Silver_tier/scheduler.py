#!/usr/bin/env python3
"""
Simple scheduler for Silver Tier AI Employee
This script handles basic scheduling of tasks
"""

import schedule
import time
import subprocess
import threading
from datetime import datetime

def run_orchestrator():
    """Run the main orchestrator"""
    print(f"[{datetime.now()}] Running orchestrator...")
    try:
        result = subprocess.run(['python', 'Silver_tier/sentinel_orchestrator.py'], 
                              capture_output=True, text=True, timeout=300)
        print(f"Orchestrator completed with return code: {result.returncode}")
        if result.stdout:
            print(f"Output: {result.stdout}")
        if result.stderr:
            print(f"Errors: {result.stderr}")
    except subprocess.TimeoutExpired:
        print("Orchestrator timed out")
    except Exception as e:
        print(f"Error running orchestrator: {e}")

def run_gmail_sentinel():
    """Run the Gmail sentinel"""
    print(f"[{datetime.now()}] Running Gmail sentinel...")
    try:
        result = subprocess.run(['python', 'Silver_tier/gmail_sentinel.py'], 
                              capture_output=True, text=True, timeout=300)
        print(f"Gmail sentinel completed with return code: {result.returncode}")
    except Exception as e:
        print(f"Error running Gmail sentinel: {e}")

def run_whatsapp_sentinel():
    """Run the WhatsApp sentinel"""
    print(f"[{datetime.now()}] Running WhatsApp sentinel...")
    try:
        result = subprocess.run(['python', 'Silver_tier/whatsapp_sentinel.py'], 
                              capture_output=True, text=True, timeout=300)
        print(f"WhatsApp sentinel completed with return code: {result.returncode}")
    except Exception as e:
        print(f"Error running WhatsApp sentinel: {e}")

def run_linkedin_skill():
    """Run the LinkedIn skill periodically"""
    print(f"[{datetime.now()}] Running LinkedIn skill...")
    # This would typically be triggered by the orchestrator based on schedule
    # For now, we'll just log that it should run

def setup_schedule():
    """Set up the scheduling"""
    # Run orchestrator every 5 minutes
    schedule.every(5).minutes.do(run_orchestrator)
    
    # Run Gmail sentinel every 10 minutes
    schedule.every(10).minutes.do(run_gmail_sentinel)
    
    # Run WhatsApp sentinel every 15 minutes
    schedule.every(15).minutes.do(run_whatsapp_sentinel)
    
    # Run LinkedIn skill on Tuesdays and Thursdays at 10am (handled by orchestrator)
    
    print("Scheduler initialized. Starting monitoring loop...")
    print("Press Ctrl+C to stop.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nScheduler stopped by user.")

if __name__ == "__main__":
    setup_schedule()
