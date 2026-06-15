"""
Tool registry for managing available tools.
"""

from typing import Dict, List, Set
from tools.base import BaseTool


class ToolRegistry:
    """
    Registry for all available tools.

    Tools are registered using the @register_tool decorator.
    """

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool_class: type) -> type:
        """
        Register a tool class.

        Args:
            tool_class: Tool class to register

        Returns:
            The same tool class (for decorator usage)

        Raises:
            ValueError: If tool name is already registered
        """
        tool = tool_class()
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered")

        self._tools[tool.name] = tool
        return tool_class

    def get(self, name: str) -> BaseTool:
        """
        Get a tool by name.

        Args:
            name: Tool name

        Returns:
            Tool instance

        Raises:
            KeyError: If tool is not found
        """
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' not found")
        return self._tools[name]

    def list_all(self) -> List[BaseTool]:
        """
        Get all registered tools.

        Returns:
            List of tool instances
        """
        return list(self._tools.values())

    def get_categories(self) -> Set[str]:
        """
        Get all unique tool categories.

        Returns:
            Set of category names
        """
        return {tool.category for tool in self._tools.values()}

    def list_by_category(self, category: str) -> List[BaseTool]:
        """
        Get tools in a specific category.

        Args:
            category: Category name

        Returns:
            List of tools in the category
        """
        return [tool for tool in self._tools.values() if tool.category == category]


# Global registry instance
registry = ToolRegistry()


def register_tool(tool_class: type) -> type:
    """
    Decorator to register a tool.

    Usage:
        @register_tool
        class MyTool(BaseTool):
            ...
    """
    return registry.register(tool_class)
