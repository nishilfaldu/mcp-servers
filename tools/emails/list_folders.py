"""
List mail folders in Outlook.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class ListFoldersTool(BaseTool):
    """List all mail folders."""

    name = "list_folders"
    description = "List all mail folders in the mailbox"
    category = "emails"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        List all mail folders.

        Returns:
            Dictionary with folders list
        """
        # Get all folders
        response = await ctx.client.get("/me/mailFolders")

        folders = response.get("value", [])

        # Format folder data
        formatted_folders = [
            {
                "id": folder.get("id"),
                "displayName": folder.get("displayName"),
                "totalItemCount": folder.get("totalItemCount"),
                "unreadItemCount": folder.get("unreadItemCount"),
                "childFolderCount": folder.get("childFolderCount"),
            }
            for folder in folders
        ]

        return {
            "folders": formatted_folders,
            "total": len(formatted_folders),
        }
