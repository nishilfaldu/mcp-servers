"""
Reply to emails in Outlook.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class ReplyEmailTool(BaseTool):
    """Reply to an existing email."""

    name = "reply_email"
    description = "Reply to an existing email message"
    category = "emails"

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "messageId" not in args:
            raise ValueError("'messageId' is required")
        if "body" not in args:
            raise ValueError("'body' is required")

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Reply to an email.

        Args:
            ctx.args.messageId: ID of the message to reply to
            ctx.args.body: Reply body content
            ctx.args.replyAll: Reply to all recipients (default: false)
            ctx.args.bodyType: Body content type - "text" or "html" (default: "text")

        Returns:
            Dictionary with success status
        """
        message_id = ctx.args["messageId"]
        body = ctx.args["body"]
        reply_all = ctx.args.get("replyAll", False)
        body_type = ctx.args.get("bodyType", "text")

        # Build reply data
        reply_data = {
            "comment": body,
        }

        # Choose endpoint based on reply type
        endpoint = f"/me/messages/{message_id}/replyAll" if reply_all else f"/me/messages/{message_id}/reply"

        # Send the reply
        await ctx.client.post(endpoint, data=reply_data)

        return {
            "success": True,
            "message": f"Reply sent successfully ({'all' if reply_all else 'sender only'})",
            "messageId": message_id,
        }
