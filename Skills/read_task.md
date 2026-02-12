# read_task.md
## Purpose
Reads task content from the vault system.

## Functionality
- Opens and parses task files from the Needs_Action directory
- Extracts task parameters and requirements
- Validates task structure and completeness
- Returns structured task data for processing

## Input
- Task file path
- Task ID

## Output
- Parsed task object with all required fields
- Validation status
- Error handling for malformed tasks