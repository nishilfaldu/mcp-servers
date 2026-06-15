"""
Base tool class for Google MCP tools.
All tools should inherit from BaseTool and implement the execute() method.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from api.client import GoogleCalendarClient


class ToolContext:
    """Context object passed to tool execute() methods."""

    def __init__(self, access_token: str, args: Dict[str, Any]):
        """
        Initialize tool context.

        Args:
            access_token: Google Calendar API access token
            args: Tool-specific arguments
        """
        self.access_token = access_token
        self.args = args
        self._client: Optional[GoogleCalendarClient] = None

    @property
    def client(self) -> GoogleCalendarClient:
        """
        Get or create Calendar API client instance.

        Returns:
            GoogleCalendarClient: Initialized API client

        Note:
            Client is lazily instantiated on first access
        """
        if self._client is None:
            self._client = GoogleCalendarClient(self.access_token)
        return self._client


class BaseTool(ABC):
    """
    Abstract base class for all Google MCP tools.

    Each tool must:
    1. Define a unique name
    2. Provide a clear description
    3. Implement the execute() method
    """

    # Tool metadata (must be overridden by subclasses)
    name: str = ""
    description: str = ""
    category: str = "general"  # "calendar", "events", etc.

    @abstractmethod
    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Execute the tool with given context.

        Args:
            ctx: Tool execution context with API client and arguments

        Returns:
            Tool result as a dictionary (will be converted to JSON)

        Raises:
            GoogleAPIError: On Calendar API errors
            ValueError: On invalid arguments
        """
        pass

    def validate_args(self, args: Dict[str, Any]) -> None:
        """
        Validate tool arguments before execution.

        Override this method to add custom argument validation.

        Args:
            args: Arguments to validate

        Raises:
            ValueError: If arguments are invalid
        """
        pass

    async def run(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Run the tool with validation and error handling.

        This method wraps execute() with:
        - Argument validation
        - Error handling
        - Consistent return format

        Args:
            ctx: Tool execution context

        Returns:
            Tool result dictionary

        Note:
            This method should NOT be overridden. Override execute() instead.
        """
        # Validate arguments
        self.validate_args(ctx.args)

        # Execute tool
        try:
            result = await self.execute(ctx)
            return result
        except Exception as e:
            # Re-raise to let main.py handle it
            raise

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name='{self.name}' category='{self.category}'>"
