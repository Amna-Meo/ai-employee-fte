#!/usr/bin/env python3
"""
AI Employee FTE System Manager
Coordinates the watcher and processor components
"""

import os
import sys
import subprocess
import threading
import time
import logging
from datetime import datetime

# Import dashboard updater
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
from dashboard_updater import update_dashboard

# Configure logging
logging.basicConfig(
    filename='Logs/system_manager.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def run_watcher():
    """Run the task watcher in a separate thread"""
    try:
        import Bronze_tier.scripts.watcher as watcher_module
        watcher = watcher_module.TaskWatcher()
        watcher.run()
    except Exception as e:
        logging.error(f"Error in watcher: {str(e)}")

def run_processor():
    """Run the task processor in a separate thread"""
    try:
        import Bronze_tier.scripts.processor as processor_module
        processor = processor_module.TaskProcessor()
        processor.run()
    except Exception as e:
        logging.error(f"Error in processor: {str(e)}")

def run_scheduler():
    """Main scheduler that coordinates the system"""
    logging.info("Starting AI Employee FTE System Manager")

    # Start watcher and processor threads
    watcher_thread = threading.Thread(target=run_watcher, daemon=True)
    processor_thread = threading.Thread(target=run_processor, daemon=True)

    watcher_thread.start()
    processor_thread.start()

    logging.info("Both watcher and processor started")

    try:
        # Keep the main thread alive
        last_dashboard_update = time.time()
        while True:
            time.sleep(1)

            # Update dashboard every 30 seconds
            if time.time() - last_dashboard_update > 30:
                try:
                    update_dashboard()
                    last_dashboard_update = time.time()
                    logging.info("Dashboard updated")
                except Exception as e:
                    logging.error(f"Error updating dashboard: {str(e)}")

            # Check if threads are still alive
            if not watcher_thread.is_alive():
                logging.warning("Watcher thread died, restarting...")
                watcher_thread = threading.Thread(target=run_watcher, daemon=True)
                watcher_thread.start()

            if not processor_thread.is_alive():
                logging.warning("Processor thread died, restarting...")
                processor_thread = threading.Thread(target=run_processor, daemon=True)
                processor_thread.start()

    except KeyboardInterrupt:
        logging.info("System manager stopped by user")

def run_single_task(task_file):
    """Process a single task file"""
    try:
        import Bronze_tier.scripts.processor as processor_module
        processor = processor_module.TaskProcessor()

        # Read the task
        task_data = processor.read_task(task_file)
        if not task_data:
            print(f"Could not read task: {task_file}")
            return False

        # Process the task
        processed_task = processor.process_task(task_data)

        # Validate the task
        validated_task = processor.validate_task(processed_task)

        # Write the result
        result_path = processor.write_result(validated_task, task_file)

        if result_path:
            print(f"Task processed successfully. Result saved to: {result_path}")
            return True
        else:
            print(f"Failed to process task: {task_file}")
            return False

    except Exception as e:
        logging.error(f"Error processing single task {task_file}: {str(e)}")
        return False

def create_sample_task(task_type="general", content="Default task content", priority="normal"):
    """Create a sample task for testing"""
    import json
    from datetime import datetime

    task_data = {
        "id": f"sample_task_{int(time.time())}",
        "type": task_type,
        "priority": priority,
        "content": content,
        "created_at": datetime.now().isoformat(),
        "status": "pending"
    }

    task_filename = f"sample_task_{task_data['id']}.json"
    task_path = os.path.join("Inbox", task_filename)

    with open(task_path, 'w') as f:
        json.dump(task_data, f, indent=2)

    print(f"Sample task created: {task_path}")

    # Move to Needs_Action for processing
    import shutil
    dest_path = os.path.join("Needs_Action", task_filename)
    shutil.move(task_path, dest_path)
    print(f"Moved task to Needs_Action: {dest_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "start":
            run_scheduler()
        elif sys.argv[1] == "single" and len(sys.argv) > 2:
            run_single_task(sys.argv[2])
        elif sys.argv[1] == "create-sample":
            content = sys.argv[2] if len(sys.argv) > 2 else "This is a sample task for testing."
            task_type = sys.argv[3] if len(sys.argv) > 3 else "general"
            create_sample_task(task_type, content)
        elif sys.argv[1] == "status":
            # Show system status
            print("# AI Employee FTE System Status")
            print(f"\n## Directories")
            print(f"- Inbox: {len(os.listdir('Inbox'))} items")
            print(f"- Needs_Action: {len(os.listdir('Needs_Action'))} items")
            print(f"- Done: {len(os.listdir('Done'))} items")
            print(f"- Logs: {len(os.listdir('Logs')) if os.path.exists('Logs') else 0} files")

            print(f"\n## Recent Activity")
            if os.path.exists('Logs/system_manager.log'):
                with open('Logs/system_manager.log', 'r') as f:
                    lines = f.readlines()
                    for line in lines[-5:]:  # Last 5 log entries
                        print(f"- {line.strip()}")
        elif sys.argv[1] == "dashboard-update":
            # Manually update the dashboard
            try:
                update_dashboard()
                print("Dashboard updated successfully!")
            except Exception as e:
                print(f"Error updating dashboard: {str(e)}")
        else:
            print("Usage:")
            print("  python system_manager.py start           - Start the full system")
            print("  python system_manager.py single <file>   - Process a single task file")
            print("  python system_manager.py create-sample [content] [type] - Create a sample task")
            print("  python system_manager.py status          - Show system status")
            print("  python system_manager.py dashboard-update - Manually update dashboard")
    else:
        print("Usage:")
        print("  python system_manager.py start           - Start the full system")
        print("  python system_manager.py single <file>   - Process a single task file")
        print("  python system_manager.py create-sample [content] [type] - Create a sample task")
        print("  python system_manager.py status          - Show system status")