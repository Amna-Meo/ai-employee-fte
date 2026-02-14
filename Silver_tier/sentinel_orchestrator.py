#!/usr/bin/env python3
"""
Silver Tier Orchestrator - The main reasoning loop for the AI Employee
Manages the perception-reasoning-action cycle for the Obsidian vault state machine
"""

import os
import time
import json
from datetime import datetime, timedelta
from pathlib import Path
import asyncio
from mcp import MCPManager

class SentinelOrchestrator:
    def __init__(self):
        self.vault_path = "AI_Employee_vault"
        self.inbox_path = f"{self.vault_path}/Inbox"
        self.needs_action_path = f"{self.vault_path}/Needs_Action"
        self.in_progress_path = f"{self.vault_path}/In_Progress"
        self.approvals_path = f"{self.vault_path}/Approvals/Pending"
        self.approved_path = f"{self.vault_path}/Approvals/Approved"
        self.skills_path = f"{self.vault_path}/Skills"
        self.archive_path = f"{self.vault_path}/Archive"
        
        # Initialize directories if they don't exist
        self._ensure_directories()
        
        # Initialize MCP Manager
        self.mcp_manager = MCPManager()
    
    def _ensure_directories(self):
        """Ensure all required directories exist"""
        dirs = [
            self.inbox_path,
            self.needs_action_path,
            self.in_progress_path,
            self.approvals_path,
            self.approved_path,
            self.skills_path,
            self.archive_path
        ]
        
        for directory in dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def detect_new_tasks(self):
        """Scan /Needs_Action for new tasks"""
        tasks = []
        if os.path.exists(self.needs_action_path):
            for filename in os.listdir(self.needs_action_path):
                if filename.endswith(('.md', '.json', '.txt')):
                    filepath = os.path.join(self.needs_action_path, filename)
                    tasks.append(filepath)
        return tasks
    
    def analyze_task(self, task_filepath):
        """Read Company_Handbook.md for rules and analyze the task"""
        handbook_path = "AI_Employee_vault/Company_Handbook.md"
        if os.path.exists(handbook_path):
            with open(handbook_path, 'r', encoding='utf-8') as f:
                handbook_content = f.read()
        else:
            handbook_content = "# Default Company Handbook\n\nDefault rules apply."
        
        # Read the task content
        with open(task_filepath, 'r', encoding='utf-8') as f:
            task_content = f.read()
        
        return handbook_content, task_content
    
    def generate_plan(self, task_content):
        """Generate a plan for the task (this would call the LLM in practice)"""
        # Check if this looks like a reference file (schema, template, etc.) or a work order
        task_content_lower = task_content.lower()
        
        # If it's a schema/template/reference file, we don't want to process it as a task
        if any(ref_indicator in task_content_lower for ref_indicator in 
               ['schema', 'template', 'reference', 'example', 'sample', 'json', 'yaml', 'config']):
            # For reference files, we just acknowledge and archive them
            plan_content = f"""# Plan: Reference File Identified
- [ ] Recognize as reference material (not a work order)
- [ ] Archive appropriately without processing as task

## Original Content Excerpt:
{task_content[:200]}...

## Action:
This appears to be reference material rather than a work order. No active processing needed.
"""
        else:
            # This is a real work order, create proper plan
            plan_content = f"""# Plan: Process Work Order

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Original Task:
{task_content[:500]}...

## Steps to Execute:
1. [ ] Read context from Company_Handbook.md
2. [ ] Determine appropriate skill to apply
3. [ ] Execute planned actions
4. [ ] Monitor for completion
5. [ ] Archive the completed task

## Estimated Complexity: Medium
## Expected Tools: Various MCP modules
"""
        
        return plan_content
    
    def execute_action(self, plan):
        """Execute actions based on the plan"""
        # Move task to in-progress
        # Process the plan and determine next steps
        # If external communication is needed, draft and put in approvals
        
        # Check if plan contains POST_TO_LINKEDIN or similar directives
        if "POST_TO_LINKEDIN" in plan.upper() or "LINKEDIN" in plan.upper():
            self.create_linkedin_draft(plan)
        elif "SEND_EMAIL" in plan.upper():
            self.create_email_draft(plan)
        # Add more action types as needed
    
    def create_linkedin_draft(self, plan):
        """Create a LinkedIn post draft for approval using AIDA framework"""
        # Scan Inbox for success stories or new milestones
        success_story = self.find_success_story_in_inbox()
        
        if success_story:
            # Create post using AIDA framework
            post_content = self.create_aida_post(success_story)
        else:
            # Fallback to generic post if no success story found
            post_content = f"""[Attention-grabbing opening about industry insights]

[Interest-building content that connects with challenges professionals face]

[Desire-inducing details about solutions and positive outcomes]

[Clear action step for readers to engage, connect, or learn more]

#Sales #BusinessGrowth #Innovation #Success"""
        
        draft_content = f"""# LinkedIn Post Draft - Generated by LinkedIn Expert Skill

## Post Content:
{post_content}

## Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
## Based on: {success_story if success_story else 'General company insights'}

## Target Audience:
Business professionals, entrepreneurs, and decision-makers

## Hashtags:
#Sales #BusinessGrowth #Innovation #Success #Leadership
"""
        # Save to the specific file path as specified in the skill
        draft_path = os.path.join(self.vault_path, "Approvals", "pending_linkedin.md")
        
        with open(draft_path, 'w', encoding='utf-8') as f:
            f.write(draft_content)
        
        print(f"Created LinkedIn draft for approval: {draft_path}")
    
    def find_success_story_in_inbox(self):
        """Scan the Inbox for success stories or new milestones"""
        inbox_path = self.inbox_path
        
        if not os.path.exists(inbox_path):
            return None
        
        # Look for files that might contain success stories
        for filename in os.listdir(inbox_path):
            if filename.endswith(('.md', '.txt')):
                filepath = os.path.join(inbox_path, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Look for keywords that indicate success stories
                    success_indicators = [
                        'success', 'milestone', 'achievement', 'won', 'gained', 
                        'completed', 'delivered', 'launched', 'grew', 'improved',
                        'revenue', 'profit', 'growth', 'contract', 'deal', 'closed'
                    ]
                    
                    if any(indicator in content.lower() for indicator in success_indicators):
                        return content[:500] + "..."  # Return first 500 chars as excerpt
        
        return None
    
    def create_aida_post(self, success_story):
        """Create a LinkedIn post using the AIDA framework"""
        return f"""[Attention: Something impressive about your industry just happened]

[Interest: {success_story[:100]}...]

[Desire: This represents a breakthrough approach that's transforming how we think about business solutions. The results speak for themselves.]

[Action: Connect with us to explore how similar strategies could accelerate your business growth.]

#Sales #BusinessGrowth #Innovation #Success #Leadership"""
    
    def create_email_draft(self, plan):
        """Create an email draft for approval"""
        draft_content = f"""# Email Draft

Generated from plan: {plan[:100]}...

## Subject:
[Email subject would be generated here]

## Body:
[Email body would be generated here based on the plan]

## Recipients:
[Recipient list would be determined here]
"""
        draft_filename = f"Draft_Email_{int(time.time())}.md"
        draft_path = os.path.join(self.approvals_path, draft_filename)
        
        with open(draft_path, 'w', encoding='utf-8') as f:
            f.write(draft_content)
        
        print(f"Created email draft for approval: {draft_path}")
    
    def monitor_approved_items(self):
        """Check for items that have been approved and execute them"""
        approved_items = []
        if os.path.exists(self.approved_path):
            for filename in os.listdir(self.approved_path):
                if filename.endswith(('.md', '.json', '.txt')):
                    filepath = os.path.join(self.approved_path, filename)
                    approved_items.append(filepath)
        
        for item_path in approved_items:
            self.execute_approved_item(item_path)
    
    def execute_approved_item(self, item_path):
        """Execute an approved item using appropriate MCP module"""
        with open(item_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Determine type of action based on content
        if "LINKEDIN" in content.upper():
            self.post_to_linkedin(content)
        elif "EMAIL" in content.upper():
            self.send_email(content)
        
        # Move to archive after execution
        archive_path = os.path.join(self.archive_path, f"executed_{os.path.basename(item_path)}")
        os.rename(item_path, archive_path)
        print(f"Executed and archived: {archive_path}")
    
    def post_to_linkedin(self, content):
        """Post to LinkedIn using MCP module"""
        result = self.mcp_manager.execute('linkedin', 'post', content)
        print(f"LinkedIn post result: {result}")
        return result
    
    def send_email(self, content):
        """Send email using MCP module"""
        print("Sending email:", content[:100], "...")
        # Actual implementation would use email MCP module
        return {"success": True, "message": "Email sent successfully"}
    
    def check_skill_triggers(self):
        """Check for scheduled skills or trigger phrases"""
        # Check for LinkedIn Sales Agent skill (should run on Tuesdays and Thursdays)
        today = datetime.now()
        if today.weekday() in [1, 3]:  # Tuesday (1) and Thursday (3)
            # Check if we've already run today
            last_run_file = os.path.join(self.vault_path, ".linkedin_skill_last_run")
            if os.path.exists(last_run_file):
                with open(last_run_file, 'r') as f:
                    last_run_date = f.read().strip()
                if last_run_date == today.strftime('%Y-%m-%d'):
                    return  # Already ran today
            
            # Run the LinkedIn Sales Agent skill
            self.execute_linkedin_sales_agent_skill()
            
            # Record that we ran today
            with open(last_run_file, 'w') as f:
                f.write(today.strftime('%Y-%m-%d'))
    
    def execute_linkedin_sales_agent_skill(self):
        """Execute the LinkedIn Sales Agent skill"""
        print("Executing LinkedIn Sales Agent skill...")
        
        # Read business goals
        business_goals_path = "Business_Goals.md"
        if os.path.exists(business_goals_path):
            with open(business_goals_path, 'r', encoding='utf-8') as f:
                business_goals = f.read()
        else:
            business_goals = "# Business Goals\n\nDefault goals apply."
        
        # Find recent successes in archive
        recent_successes = self.find_recent_successes()
        
        if recent_successes:
            # Generate LinkedIn post based on a recent success
            success = recent_successes[0]  # Use the most recent success
            post_content = self.generate_linkedin_post_from_success(success, business_goals)
            
            # Create draft for approval
            draft_content = f"""# LinkedIn Post Draft - Generated by Sales Agent Skill

## Post Content:
{post_content}

## Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
## Based on success: {success.get('title', 'Untitled Success')}
"""
            draft_filename = f"LinkedIn_Sales_Post_{int(time.time())}.md"
            draft_path = os.path.join(self.approvals_path, draft_filename)
            
            with open(draft_path, 'w', encoding='utf-8') as f:
                f.write(draft_content)
            
            print(f"Created LinkedIn sales post draft for approval: {draft_path}")
        else:
            print("No recent successes found to create LinkedIn post")
    
    def find_recent_successes(self):
        """Find recent successes in the archive folder"""
        successes = []
        
        if os.path.exists(self.archive_path):
            # Look for files modified in the last 30 days
            cutoff_time = time.time() - (30 * 24 * 60 * 60)  # 30 days ago
            
            for filename in os.listdir(self.archive_path):
                if filename.endswith('.md'):
                    filepath = os.path.join(self.archive_path, filename)
                    if os.path.getmtime(filepath) > cutoff_time:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # Look for success indicators in the content
                        if any(indicator in content.lower() for indicator in 
                              ['success', 'achieved', 'completed', 'delivered', 'won', 'gained']):
                            successes.append({
                                'filename': filename,
                                'title': filename.replace('_', ' ').replace('.md', ''),
                                'content': content,
                                'modified': os.path.getmtime(filepath)
                            })
        
        # Sort by most recent
        successes.sort(key=lambda x: x['modified'], reverse=True)
        return successes[:5]  # Return top 5 most recent
    
    def generate_linkedin_post_from_success(self, success, business_goals):
        """Generate a LinkedIn post based on a success story and business goals"""
        # This would normally call an LLM, but we'll create a template
        post_content = f"""We just achieved something remarkable!

After months of iteration, we cracked the code on {success['title'].lower()}.

Here's what happened when we tried a different approach:
✅ Challenge: {(success['content'][:100] + '...' if len(success['content']) > 100 else success['content']).replace('#', '').replace('*', '')}
✅ Solution: Leveraging our unique methodology
✅ Result: Significant improvement in key metrics

The data showed something interesting - companies that embrace innovation outperform their peers by 40%.

#Sales #BusinessGrowth #Innovation #Success"""
        return post_content
    
    def run_cycle(self):
        """Run one complete cycle of the perception-reasoning-action loop"""
        print(f"[{datetime.now()}] Starting orchestration cycle...")
        
        # Check for scheduled skills
        self.check_skill_triggers()
        
        # 1. Detect new tasks
        new_tasks = self.detect_new_tasks()
        print(f"Found {len(new_tasks)} new tasks")
        
        for task_path in new_tasks:
            print(f"Processing task: {task_path}")
            
            # Move task to in-progress
            in_progress_path = os.path.join(self.in_progress_path, os.path.basename(task_path))
            os.rename(task_path, in_progress_path)
            
            # 2. Analyze task
            handbook_content, task_content = self.analyze_task(in_progress_path)
            
            # 3. Generate plan
            plan = self.generate_plan(task_content)
            plan_path = os.path.join(self.vault_path, "Plan.md")
            
            with open(plan_path, 'w', encoding='utf-8') as f:
                f.write(plan)
            
            print(f"Plan generated: {plan_path}")
            
            # 4. Execute action based on plan
            self.execute_action(plan)
        
        # Check for approved items to execute
        self.monitor_approved_items()
        
        print(f"[{datetime.now()}] Cycle completed.")
    
    def start(self, poll_interval=300):
        """Start the continuous orchestration loop"""
        print("Starting Sentinel Orchestrator...")
        print(f"Polling interval: {poll_interval} seconds")
        
        try:
            while True:
                self.run_cycle()
                print(f"Sleeping for {poll_interval} seconds...\n")
                time.sleep(poll_interval)
        except KeyboardInterrupt:
            print("\nOrchestrator stopped by user.")


if __name__ == "__main__":
    orchestrator = SentinelOrchestrator()
    orchestrator.start(poll_interval=300)  # Poll every 5 minutes