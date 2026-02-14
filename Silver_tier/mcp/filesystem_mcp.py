"""
Filesystem MCP module for managing the Obsidian Vault
"""

import os
from pathlib import Path
from .mcp_base import MCPBase


class FileSystemMCP(MCPBase):
    """MCP module for managing the Obsidian Vault filesystem"""
    
    def execute(self, action, *args, **kwargs):
        """
        Execute filesystem operations
        
        Actions:
        - move: Move a file from one location to another
        - copy: Copy a file from one location to another
        - create: Create a new file with content
        - delete: Delete a file
        - read: Read a file's content
        - list: List files in a directory
        """
        if action == "move":
            src, dst = args
            Path(dst).parent.mkdir(parents=True, exist_ok=True)
            os.rename(src, dst)
            return f"Moved {src} to {dst}"
        
        elif action == "copy":
            src, dst = args
            Path(dst).parent.mkdir(parents=True, exist_ok=True)
            with open(src, 'r', encoding='utf-8') as f:
                content = f.read()
            with open(dst, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Copied {src} to {dst}"
        
        elif action == "create":
            filepath, content = args
            Path(filepath).parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Created file {filepath}"
        
        elif action == "delete":
            filepath = args[0]
            os.remove(filepath)
            return f"Deleted file {filepath}"
        
        elif action == "read":
            filepath = args[0]
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        
        elif action == "list":
            directory = args[0]
            files = os.listdir(directory) if os.path.exists(directory) else []
            return files
        
        else:
            raise ValueError(f"Unsupported filesystem action: {action}")