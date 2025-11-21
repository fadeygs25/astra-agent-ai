"""Tool calling - Execute tools/functions"""

from typing import Dict, Any, List, Callable, Optional
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class Tool(ABC):
    """Base tool class"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tool with given inputs"""
        pass
    
    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for function calling"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }


class FunctionTool(Tool):
    """Tool wrapper for Python functions"""
    
    def __init__(self, name: str, description: str, func: Callable, schema: Optional[Dict[str, Any]] = None):
        super().__init__(name, description)
        self.func = func
        self.schema_override = schema
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute wrapped function"""
        try:
            result = self.func(**inputs)
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            logger.error(f"Error executing tool {self.name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema"""
        if self.schema_override:
            return {
                "name": self.name,
                "description": self.description,
                "parameters": self.schema_override
            }
        return super().get_schema()


class ToolCalling:
    """Tool calling manager"""
    
    def __init__(self):
        self.tools: Dict[str, Tool] = {}
    
    def register_tool(self, tool: Tool):
        """Register a tool"""
        self.tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")
    
    def register_function(
        self,
        name: str,
        description: str,
        func: Callable,
        schema: Optional[Dict[str, Any]] = None
    ):
        """Register a function as a tool"""
        tool = FunctionTool(name, description, func, schema)
        self.register_tool(tool)
    
    def execute_tool(self, tool_name: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool"""
        if tool_name not in self.tools:
            return {
                "success": False,
                "error": f"Tool {tool_name} not found"
            }
        
        tool = self.tools[tool_name]
        logger.info(f"Executing tool: {tool_name}")
        
        result = tool.execute(inputs)
        
        # Log execution
        logger.debug(f"Tool {tool_name} result: {result}")
        
        return result
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tool names"""
        return list(self.tools.keys())
    
    def get_tool_schemas(self) -> List[Dict[str, Any]]:
        """Get schemas for all tools (for function calling)"""
        return [tool.get_schema() for tool in self.tools.values()]

