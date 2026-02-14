"""
Base classes for MCP (Machine Control Protocol) modules
"""

from abc import ABC, abstractmethod


class MCPBase(ABC):
    """Abstract base class for all MCP modules"""
    
    @abstractmethod
    def execute(self, *args, **kwargs):
        """Execute the specific action for this MCP module"""
        pass