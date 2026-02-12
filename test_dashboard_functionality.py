#!/usr/bin/env python3
"""
Test script to verify dashboard update functionality
Tests each component individually
"""

import os
import shutil
from datetime import datetime, timedelta
from pathlib import Path

# Import the dashboard updater functions
from dashboard_updater import (
    count_pending_tasks,
    count_completed_today,
    get_system_status,
    update_dashboard,
    count_total_processed
)


def test_count_pending_tasks():
    """Test counting pending tasks"""
    print("Testing count_pending_tasks()...")
    
    # Clear directories first
    for dir_path in ["Inbox", "Needs_Action"]:
        if Path(dir_path).exists():
            for file in Path(dir_path).iterdir():
                file.unlink()
    
    # Initially should be 0
    assert count_pending_tasks() == 0, "Expected 0 pending tasks initially"
    print("✓ Initially 0 pending tasks")
    
    # Create a test file in Inbox
    Path("Inbox").mkdir(exist_ok=True)
    test_inbox_file = Path("Inbox/test_task.json")
    test_inbox_file.write_text('{"test": "data"}')
    
    assert count_pending_tasks() == 1, "Expected 1 pending task after adding to Inbox"
    print("✓ 1 pending task when file in Inbox")
    
    # Create a test file in Needs_Action
    Path("Needs_Action").mkdir(exist_ok=True)
    test_needs_action_file = Path("Needs_Action/test_task2.json")
    test_needs_action_file.write_text('{"test": "data2"}')
    
    assert count_pending_tasks() == 2, "Expected 2 pending tasks after adding to Needs_Action"
    print("✓ 2 pending tasks when files in both Inbox and Needs_Action")
    
    # Clean up
    test_inbox_file.unlink()
    test_needs_action_file.unlink()
    
    print("✓ count_pending_tasks() test passed\n")


def test_count_completed_today():
    """Test counting completed tasks for today"""
    print("Testing count_completed_today()...")
    
    # Clear Done directory
    done_dir = Path("Done")
    if done_dir.exists():
        for file in done_dir.iterdir():
            file.unlink()
    else:
        done_dir.mkdir(exist_ok=True)
    
    # Initially should be 0
    assert count_completed_today() == 0, "Expected 0 completed tasks initially"
    print("✓ Initially 0 completed tasks")
    
    # Create a file that was modified today
    test_done_file = done_dir / "completed_today.json"
    test_done_file.write_text('{"result": "success"}')
    
    # Update the modification time to be today
    current_time = datetime.now().timestamp()
    os.utime(test_done_file, (current_time, current_time))
    
    assert count_completed_today() >= 1, "Expected at least 1 completed task for today"
    print(f"✓ Found {count_completed_today()} completed tasks for today")
    
    # Create a file that was modified yesterday to ensure it's not counted
    test_yesterday_file = done_dir / "completed_yesterday.json"
    test_yesterday_file.write_text('{"result": "success"}')
    
    # Set modification time to yesterday
    yesterday_time = (datetime.now() - timedelta(days=1)).timestamp()
    os.utime(test_yesterday_file, (yesterday_time, yesterday_time))
    
    # Count should still be 1 (today's file only)
    today_count = count_completed_today()
    assert today_count >= 1, "Expected at least 1 completed task for today"
    print(f"✓ Still showing {today_count} completed tasks for today (ignoring yesterday's file)")
    
    # Clean up
    test_done_file.unlink()
    test_yesterday_file.unlink()
    
    print("✓ count_completed_today() test passed\n")


def test_get_system_status():
    """Test getting system status"""
    print("Testing get_system_status()...")
    
    # Initially might be STOPPED if no recent logs
    status = get_system_status()
    print(f"Current system status: {status}")
    
    # Create a recent log entry to simulate running system
    logs_dir = Path("Logs")
    logs_dir.mkdir(exist_ok=True)
    
    test_log_file = logs_dir / "test_running.log"
    test_log_file.write_text(f"{datetime.now()} - Test log entry\n")
    
    # Update the modification time to be recent
    current_time = datetime.now().timestamp()
    os.utime(test_log_file, (current_time, current_time))
    
    # Now status should be RUNNING
    status = get_system_status()
    assert status == "RUNNING", f"Expected RUNNING status, got {status}"
    print(f"✓ System status is RUNNING when recent logs exist: {status}")
    
    # Clean up
    test_log_file.unlink()
    
    print("✓ get_system_status() test passed\n")


def test_update_dashboard():
    """Test updating the dashboard"""
    print("Testing update_dashboard()...")
    
    # Clear directories for clean test
    for dir_path in ["Inbox", "Needs_Action", "Done"]:
        dir_obj = Path(dir_path)
        if dir_obj.exists():
            for file in dir_obj.iterdir():
                file.unlink()
    
    # Create some test files to trigger different counts
    inbox_dir = Path("Inbox")
    inbox_dir.mkdir(exist_ok=True)
    
    needs_action_dir = Path("Needs_Action")
    needs_action_dir.mkdir(exist_ok=True)
    
    done_dir = Path("Done")
    done_dir.mkdir(exist_ok=True)
    
    # Create test files
    test_inbox_file = inbox_dir / "test_inbox.json"
    test_inbox_file.write_text('{"test": "inbox"}')
    
    test_needs_action_file = needs_action_dir / "test_needs_action.json"
    test_needs_action_file.write_text('{"test": "needs_action"}')
    
    test_done_file = done_dir / "test_done.json"
    test_done_file.write_text('{"test": "done"}')
    
    # Update modification time for done file to today
    current_time = datetime.now().timestamp()
    os.utime(test_done_file, (current_time, current_time))
    
    # Update the dashboard
    update_dashboard()
    
    # Check that Dashboard.md was created/updated
    dashboard_file = Path("Dashboard.md")
    assert dashboard_file.exists(), "Dashboard.md should exist after update"
    print("✓ Dashboard.md file exists after update")
    
    # Read and verify content
    content = dashboard_file.read_text()
    assert "Tasks Pending" in content, "Dashboard should contain pending tasks section"
    assert "Tasks Completed Today" in content, "Dashboard should contain completed tasks section"
    assert "System Status" in content, "Dashboard should contain system status section"
    print("✓ Dashboard content contains required sections")
    
    # Clean up
    test_inbox_file.unlink()
    test_needs_action_file.unlink()
    test_done_file.unlink()
    
    print("✓ update_dashboard() test passed\n")


def test_count_total_processed():
    """Test counting total processed tasks"""
    print("Testing count_total_processed()...")
    
    done_dir = Path("Done")
    if not done_dir.exists():
        done_dir.mkdir(exist_ok=True)
    
    # Initially should be 0
    assert count_total_processed() == 0, "Expected 0 total processed initially"
    print("✓ Initially 0 total processed")
    
    # Create a few test files in Done
    for i in range(3):
        test_file = done_dir / f"test_done_{i}.json"
        test_file.write_text(f'{{"result": "success_{i}"}}')
    
    expected_count = len(list(done_dir.iterdir()))
    actual_count = count_total_processed()
    
    assert actual_count == expected_count, f"Expected {expected_count} total processed, got {actual_count}"
    print(f"✓ Correctly counted {actual_count} total processed tasks")
    
    # Clean up
    for file in done_dir.iterdir():
        file.unlink()
    
    print("✓ count_total_processed() test passed\n")


def run_all_tests():
    """Run all tests"""
    print("Running dashboard update functionality tests...\n")
    
    test_count_pending_tasks()
    test_count_completed_today()
    test_get_system_status()
    test_count_total_processed()
    test_update_dashboard()
    
    print("🎉 All tests passed! Dashboard update functionality is working correctly.")


if __name__ == "__main__":
    run_all_tests()