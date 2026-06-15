"""
Delete emails in Outlook.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class DeleteEmailTool(BaseTool):
    """Delete an email message."""

    name = "delete_email"
    description = "Delete an email message (moves to deleted items)"
    category = "emails"

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "messageId" not in args:
            raise ValueError("'messageId' is required")

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Delete an email.

        Args:
            ctx.args.messageId: ID of the message to delete

        Returns:
            Dictionary with success status
        """
        message_id = ctx.args["messageId"]

        # Delete the message (moves to deleted items)
        await ctx.client.delete(f"/me/messages/{message_id}")

        return {
            "success": True,
            "message": "Email deleted successfully",
            "messageId": message_id,
        }
