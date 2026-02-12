# write_result.md
## Purpose
Writes processing results back into the task file and moves it to the appropriate location.

## Functionality
- Updates the original task file with results
- Adds timestamp and processing metadata
- Moves completed task to the Done directory
- Logs the completion in the system logs
- Maintains audit trail of all actions

## Input
- Original task file path
- Processing results
- Task status (completed/failed)

## Output
- Updated task file in Done directory
- Log entry in system logs
- Success/failure confirmation