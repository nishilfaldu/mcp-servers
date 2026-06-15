"""
Mark emails as read or unread in Outlook.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class MarkReadTool(BaseTool):
    """Mark an email as read or unread."""

    name = "mark_read"
    description = "Mark an email as read or unread"
    category = "emails"

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "messageId" not in args:
            raise ValueError("'messageId' is required")

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Mark email as read/unread.

        Args:
            ctx.args.messageId: ID of the message
            ctx.args.isRead: Mark as read (true) or unread (false) - default: true

        Returns:
            Dictionary with success status
        """
        message_id = ctx.args["messageId"]
        is_read = ctx.args.get("isRead", True)

        # Update the message
        await ctx.client.patch(
            f"/me/messages/{message_id}",
            data={"isRead": is_read}
        )

        return {
            "success": True,
            "message": f"Email marked as {'read' if is_read else 'unread'}",
            "messageId": message_id,
        }
