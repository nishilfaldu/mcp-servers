"""
Empty inbox by deleting all emails.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class EmptyInboxTool(BaseTool):
    """Empty inbox by deleting all emails."""

    name = "empty_inbox"
    description = "Delete all emails from inbox (use with caution!)"
    category = "emails"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Empty inbox by deleting all emails.

        Args:
            ctx.args.onlyRead: Only delete read emails (default: false)

        Returns:
            Dictionary with deletion count and status
        """
        only_read = ctx.args.get("onlyRead", False)

        # Build query parameters
        params = {
            "$select": "id",
        }

        # Add filter for read emails if specified
        if only_read:
            params["$filter"] = "isRead eq true"

        # Get all inbox messages
        response = await ctx.client.get("/me/mailFolders/inbox/messages", params=params)

        emails = response.get("value", [])
        deleted_count = 0

        # Delete each email
        for email in emails:
            try:
                await ctx.client.delete(f"/me/messages/{email['id']}")
                deleted_count += 1
            except Exception as e:
                # Continue on error to delete as many as possible
                pass

        return {
            "success": True,
            "message": f"Deleted {deleted_count} email(s) from inbox",
            "deletedCount": deleted_count,
            "totalFound": len(emails),
        }
