#!/usr/bin/env python3
"""
Dashboard Updater Module
Updates Dashboard.md with operational metrics
"""

import os
import json
from datetime import datetime, date
from pathlib import Path


def count_pending_tasks():
    """
    Count pending tasks in Inbox and Needs_Action directories
    """
    inbox_count = 0
    needs_action_count = 0
    
    # Count files in Inbox directory
    inbox_dir = Path("Inbox")
    if inbox_dir.exists():
        inbox_count = len([f for f in inbox_dir.iterdir() if f.is_file()])
    
    # Count files in Needs_Action directory
    needs_action_dir = Path("Needs_Action")
    if needs_action_dir.exists():
        needs_action_count = len([f for f in needs_action_dir.iterdir() if f.is_file()])
    
    return inbox_count + needs_action_count


def count_completed_today():
    """
    Count tasks completed today by checking the Done directory
    """
    today = date.today()
    completed_today = 0
    
    done_dir = Path("Done")
    if done_dir.exists():
        for file_path in done_dir.iterdir():
            if file_path.is_file():
                # Get the file's modification time
                mod_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                
                # Check if the file was modified today
                if mod_time.date() == today:
                    completed_today += 1
    
    return completed_today


def get_system_status():
    """
    Determine system running status by checking log files and process indicators
    """
    # Check if recent log entries exist in the last hour
    logs_dir = Path("Logs")
    if logs_dir.exists():
        for log_file in logs_dir.iterdir():
            if log_file.is_file() and log_file.suffix == ".log":
                mod_time = datetime.fromtimestamp(log_file.stat().st_mtime)
                
                # If any log was updated in the last hour, consider system active
                if (datetime.now() - mod_time).seconds < 3600:
                    return "RUNNING"
    
    # If no recent log activity, check if process files exist
    # This could indicate the system is running but not logging actively
    if (logs_dir / "system_manager.log").exists():
        return "RUNNING"
    
    return "STOPPED"


def update_dashboard():
    """
    Update Dashboard.md with current operational metrics
    """
    pending_count = count_pending_tasks()
    completed_today_count = count_completed_today()
    system_status = get_system_status()
    
    # Create the dashboard content
    dashboard_content = f"""# AI Employee Dashboard

## Tasks Pending
- Total pending tasks: {pending_count}

## Tasks Completed Today
- Tasks completed today: {completed_today_count}

## System Status
- Status: {system_status}
- Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Directory Overview
- Inbox: {len(list(Path('Inbox').iterdir())) if Path('Inbox').exists() else 0} items
- Needs_Action: {len(list(Path('Needs_Action').iterdir())) if Path('Needs_Action').exists() else 0} items
- Done: {len(list(Path('Done').iterdir())) if Path('Done').exists() else 0} items

## Performance Metrics
- Total tasks processed: {count_total_processed()}
- Success rate: {calculate_success_rate():.1f}%

## Alerts
- None
"""
    
    # Write the updated content to Dashboard.md
    with open("Dashboard.md", "w") as f:
        f.write(dashboard_content)


def count_total_processed():
    """
    Count total tasks ever processed by looking at Done directory
    """
    done_dir = Path("Done")
    if done_dir.exists():
        return len([f for f in done_dir.iterdir() if f.is_file()])
    return 0


def calculate_success_rate():
    """
    Calculate success rate based on processed vs failed tasks
    """
    total_processed = count_total_processed()
    if total_processed == 0:
        return 100.0
    
    # For now, assuming all tasks in Done are successful
    # In a more complex system, we might track failed tasks separately
    successful_tasks = total_processed
    return (successful_tasks / total_processed) * 100 if total_processed > 0 else 100.0


if __name__ == "__main__":
    update_dashboard()
    print("Dashboard updated successfully!")