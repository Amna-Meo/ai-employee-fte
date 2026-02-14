# process_task.md
## Purpose
Performs the assigned operation based on task type.

## Supported Operations
- **Summarize**: Condenses long documents or emails into key points
- **Reply**: Generates appropriate responses to communications
- **Classify**: Categorizes tasks or documents based on predefined labels
- **Analyze**: Performs data analysis and generates insights
- **Schedule**: Creates calendar entries or reminders
- **File**: Organizes and manages documents

## Processing Flow
1. Determine task type from metadata
2. Load required resources and context
3. Execute appropriate processing function
4. Validate output quality
5. Prepare result for writing

## Input
- Parsed task object from read_task
- Context and supporting data
- Processing parameters

## Output
- Processed result data
- Processing status and metrics
- Error handling for failures