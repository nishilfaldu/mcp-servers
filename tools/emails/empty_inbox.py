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
            ctx.args.folder: Folder to empty (default: junkemail)
            ctx.args.inboxType: For inbox folder: "focused" or "other"

        Returns:
            Dictionary with deletion count and status
        """
        folder = ctx.args.get("folder", "junkemail")
        inbox_type = ctx.args.get("inboxType")
        deleted_count = 0
        batch_size = 100

        # Paginate through all messages
        while True:
            # Build params
            params = {"$select": "id", "$top": batch_size}

            # Add inbox type filter for inbox folder
            # Graph API expects capitalized values: "Focused" or "Other"
            if folder == "inbox" and inbox_type:
                capitalized_type = inbox_type.capitalize()
                params["$filter"] = f"inferenceClassification eq '{capitalized_type}'"

            # Get batch of messages
            response = await ctx.client.get(
                f"/me/mailFolders/{folder}/messages",
                params=params
            )

            emails = response.get("value", [])

            # No more messages, done
            if not emails:
                break

            # Delete each email in batch
            for email in emails:
                try:
                    await ctx.client.delete(f"/me/messages/{email['id']}")
                    deleted_count += 1
                except Exception as e:
                    # Continue on error to delete as many as possible
                    pass

        location = f"{folder} ({inbox_type})" if inbox_type else folder
        return {
            "success": True,
            "message": f"Deleted {deleted_count} email(s) from {location}",
            "deletedCount": deleted_count,
            "folder": folder,
        }
