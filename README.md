# AI Employee FTEs System

This is an autonomous AI employee system that processes tasks from an inbox-like workflow system. The system mimics human employees by monitoring for tasks, processing them according to company policies, and reporting results.

## Architecture

### Core Components

1. **Dashboard.md** - Shows system status, pending/completed tasks, and performance metrics (automatically updated)
2. **Company_Handbook.md** - Defines company rules, tone guidelines, safety policies, and approval requirements
3. **Inbox/** - Monitored by the watcher for new tasks
4. **Needs_Action/** - Contains tasks ready for processing
5. **Done/** - Completed tasks with results
6. **Reports/** - Daily/weekly summaries
7. **Skills/** - Reusable modules for different task types
8. **Logs/** - Execution logs and system activity
9. **scripts/** - Core system scripts

### Skills System

- `read_task.md` - Reads and parses task files
- `process_task.md` - Performs the actual task operations (summarize, reply, classify, etc.)
- `write_result.md` - Writes results back and moves tasks to Done/
- `validate_task.md` - Validates completion against handbook policies

### Scripts

- `scripts/watcher.py` - Monitors email/files for new tasks
- `scripts/processor.py` - Processes tasks according to their type
- `system_manager.py` - Coordinates the entire system

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables for email monitoring (optional):
```bash
export EMAIL_USER=your-email@gmail.com
export EMAIL_PASSWORD=your-app-password
export EMAIL_HOST=imap.gmail.com
```

3. Create a sample task to test the system:
```bash
python system_manager.py create-sample "Please summarize the quarterly report" summarize
```

## Usage

### Start the Full System
```bash
python system_manager.py start
```

### Check System Status
```bash
python system_manager.py status
```

### Update Dashboard Manually
```bash
python system_manager.py dashboard-update
```

### Process a Single Task
```bash
python system_manager.py single Needs_Action/task_file.json
```

### Create Sample Tasks
```bash
python system_manager.py create-sample "Your task content here" [task-type]
```

Supported task types: `general`, `summarize`, `reply`, `classify`, `analyze`

## How It Works

1. The **watcher** monitors email accounts or designated folders for new tasks
2. New tasks are placed in the **Inbox** directory
3. Tasks are moved to **Needs_Action** for processing
4. The **processor** reads tasks using the `read_task` skill
5. Tasks are processed according to their type using the `process_task` skill
6. Results are validated using the `validate_task` skill against company policies
7. Final results are written using the `write_result` skill and moved to **Done**
8. All activities are logged in the **Logs** directory

## Security & Compliance

- All actions are validated against the Company Handbook
- Complete audit trail maintained in logs
- Sensitive data handling follows defined policies
- Approval required for high-impact decisions

## Development

The system is designed to be extensible. To add new task types:
1. Update the `process_task.md` to document the new capability
2. Modify the processor to handle the new task type
3. Update the Company Handbook if new policies are needed