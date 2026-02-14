"""
MCP Manager - Main controller for all MCP modules
"""

from .filesystem_mcp import FileSystemMCP
from .linkedin_mcp import LinkedInMCP
from .browser_mcp import BrowserMCP


class MCPManager:
    """Manager class to handle multiple MCP modules"""
    
    def __init__(self):
        self.modules = {
            'filesystem': FileSystemMCP(),
            'linkedin': LinkedInMCP(),
            'browser': BrowserMCP()
        }
    
    def execute(self, module_name, action, *args, **kwargs):
        """Execute an action using the specified MCP module"""
        if module_name not in self.modules:
            raise ValueError(f"MCP module '{module_name}' not found")
        
        module = self.modules[module_name]
        return module.execute(action, *args, **kwargs)
    
    def register_module(self, name, module_instance):
        """Register a new MCP module"""
        self.modules[name] = module_instance