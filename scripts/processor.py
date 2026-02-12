#!/usr/bin/env python3
"""
AI Employee Task Processor
Processes tasks from the Needs_Action directory
"""

import os
import json
import time
from datetime import datetime
import logging
from pathlib import Path

# Get the project root directory (one level up from scripts)
PROJECT_ROOT = Path(__file__).parent.parent

# Configure logging
logging.basicConfig(
    filename=PROJECT_ROOT / 'Logs' / 'processor.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class TaskProcessor:
    def __init__(self):
        self.needs_action_dir = PROJECT_ROOT / "Needs_Action"
        self.done_dir = PROJECT_ROOT / "Done"
        self.skills_dir = PROJECT_ROOT / "Skills"

        # Create directories if they don't exist
        os.makedirs(self.done_dir, exist_ok=True)
        os.makedirs(PROJECT_ROOT / "Logs", exist_ok=True)

    def load_company_handbook(self):
        """Load company handbook for policy reference"""
        try:
            with open(PROJECT_ROOT / "Company_Handbook.md", "r") as f:
                return f.read()
        except FileNotFoundError:
            logging.warning("Company_Handbook.md not found")
            return ""

    def read_task(self, task_file_path):
        """Read and parse task file"""
        try:
            if task_file_path.endswith('.json'):
                with open(task_file_path, 'r') as f:
                    task_data = json.load(f)
            else:
                with open(task_file_path, 'r') as f:
                    content = f.read()
                # Create a basic task structure for non-JSON files
                task_data = {
                    "id": os.path.basename(task_file_path),
                    "type": "general",
                    "priority": "normal",
                    "content": content,
                    "created_at": datetime.now().isoformat(),
                    "status": "pending"
                }

            logging.info(f"Read task: {task_data.get('id', 'unknown')}")
            return task_data
        except Exception as e:
            logging.error(f"Error reading task {task_file_path}: {str(e)}")
            return None

    def process_task(self, task_data):
        """Process the task based on its type"""
        task_type = task_data.get("type", "general")
        content = task_data.get("content", "")

        logging.info(f"Processing {task_type} task: {task_data.get('id', 'unknown')}")

        # Simulate different processing based on task type
        if task_type == "summarize":
            result = self.summarize_content(content)
        elif task_type == "reply":
            result = self.generate_reply(content)
        elif task_type == "classify":
            result = self.classify_content(content)
        elif task_type == "analyze":
            result = self.analyze_data(content)
        else:
            # General processing
            result = {
                "processed_content": f"Processed: {content[:100]}...",
                "processing_notes": "Task processed by AI employee",
                "completion_time": datetime.now().isoformat()
            }

        # Add processing metadata
        result["processed_by"] = "AI_Employee_FTE"
        result["processing_timestamp"] = datetime.now().isoformat()

        task_data["result"] = result
        task_data["status"] = "completed"

        logging.info(f"Completed task: {task_data.get('id', 'unknown')}")
        return task_data

    def summarize_content(self, content):
        """Summarize long content"""
        # Simple summarization - in reality, this would use more sophisticated methods
        sentences = content.split('.')
        summary_length = min(len(sentences), 3)  # Take first 3 sentences
        summary = '.'.join(sentences[:summary_length]) + "."

        return {
            "original_length": len(content),
            "summary": summary,
            "summary_ratio": len(summary) / len(content) if content else 0
        }

    def generate_reply(self, content):
        """Generate a professional reply"""
        return {
            "generated_reply": f"Thank you for your message regarding: {content[:50]}...",
            "recommendation": "Please review and approve this response before sending"
        }

    def classify_content(self, content):
        """Classify content into categories"""
        categories = ["General Inquiry", "Technical Support", "Sales", "HR", "Finance"]

        # Simple classification based on keywords
        content_lower = content.lower()
        if any(word in content_lower for word in ["bug", "error", "technical", "system"]):
            category = "Technical Support"
        elif any(word in content_lower for word in ["sale", "customer", "revenue", "deal"]):
            category = "Sales"
        elif any(word in content_lower for word in ["employee", "hr", "benefit", "policy"]):
            category = "HR"
        elif any(word in content_lower for word in ["budget", "cost", "expense", "finance"]):
            category = "Finance"
        else:
            category = "General Inquiry"

        return {
            "category": category,
            "confidence": 0.8,
            "keywords_found": [word for word in ["bug", "sale", "employee", "budget"] if word in content_lower]
        }

    def analyze_data(self, content):
        """Perform basic data analysis"""
        return {
            "word_count": len(content.split()),
            "character_count": len(content),
            "analysis_summary": "Basic analysis completed",
            "key_metrics": {
                "length": len(content),
                "complexity_score": len(set(content.split())) / len(content.split()) if content.split() else 0
            }
        }

    def validate_task(self, task_data):
        """Validate task completion against handbook policies"""
        handbook = self.load_company_handbook()
        validation_report = {
            "completeness": True,
            "handbook_compliance": True,
            "approval_required": False,
            "quality_check": "pass",
            "issues": [],
            "validation_timestamp": datetime.now().isoformat()
        }

        # Check if task has required fields
        if not task_data.get("result"):
            validation_report["completeness"] = False
            validation_report["issues"].append("Task result is missing")

        # Check for handbook compliance (basic check)
        result_content = str(task_data.get("result", ""))
        if len(result_content) < 10:
            validation_report["quality_check"] = "warning"
            validation_report["issues"].append("Result content seems too short")

        # Determine if approval is needed (simple heuristic)
        if task_data.get("priority") == "high" or len(result_content) > 1000:
            validation_report["approval_required"] = True

        task_data["validation"] = validation_report
        return task_data

    def write_result(self, task_data, original_file_path):
        """Write the processed task result back and move to Done directory"""
        try:
            task_id = task_data.get("id", f"task_{int(time.time())}")
            result_filename = f"{task_id}_result.json"
            result_path = os.path.join(self.done_dir, result_filename)

            with open(result_path, 'w') as f:
                json.dump(task_data, f, indent=2)

            # Remove original task from Needs_Action
            if os.path.exists(original_file_path):
                os.remove(original_file_path)

            logging.info(f"Wrote result to: {result_path}")
            return result_path

        except Exception as e:
            logging.error(f"Error writing result for {task_data.get('id', 'unknown')}: {str(e)}")
            return None

    def process_next_task(self):
        """Process the next available task in Needs_Action directory"""
        task_files = []
        for filename in os.listdir(self.needs_action_dir):
            if filename.endswith(('.json', '.txt', '.md')):
                task_files.append(os.path.join(self.needs_action_dir, filename))

        if not task_files:
            logging.info("No tasks to process")
            return False

        # Process the first available task
        task_file = task_files[0]
        logging.info(f"Processing task: {task_file}")

        # Read task
        task_data = self.read_task(task_file)
        if not task_data:
            return False

        # Process task
        processed_task = self.process_task(task_data)

        # Validate task
        validated_task = self.validate_task(processed_task)

        # Write result
        result_path = self.write_result(validated_task, task_file)

        if result_path:
            logging.info(f"Successfully processed task: {validated_task.get('id', 'unknown')}")
            return True
        else:
            logging.error(f"Failed to write result for task: {validated_task.get('id', 'unknown')}")
            return False

    def run(self):
        """Main processing loop"""
        logging.info("Starting Task Processor...")

        while True:
            try:
                # Process one task at a time
                task_processed = self.process_next_task()

                if not task_processed:
                    logging.info("No tasks available, waiting...")
                    time.sleep(10)  # Wait before checking again
                else:
                    # Brief pause between tasks
                    time.sleep(1)

            except KeyboardInterrupt:
                logging.info("Processor stopped by user")
                break
            except Exception as e:
                logging.error(f"Error in processor loop: {str(e)}")
                time.sleep(10)

if __name__ == "__main__":
    processor = TaskProcessor()
    processor.run()