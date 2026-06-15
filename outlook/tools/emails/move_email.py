"""
Move emails between folders in Outlook.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class MoveEmailTool(BaseTool):
    """Move an email to a different folder."""

    name = "move_email"
    description = "Move an email to a different folder"
    category = "emails"

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "messageId" not in args:
            raise ValueError("'messageId' is required")
        if "destinationFolder" not in args:
            raise ValueError("'destinationFolder' is required")

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Move email to folder.

        Args:
            ctx.args.messageId: ID of the message to move
            ctx.args.destinationFolder: Destination folder name or ID

        Returns:
            Dictionary with success status and new message ID
        """
        message_id = ctx.args["messageId"]
        destination_folder = ctx.args["destinationFolder"]

        # Move the message
        response = await ctx.client.post(
            f"/me/messages/{message_id}/move",
            data={"destinationId": destination_folder}
        )

        return {
            "success": True,
            "message": f"Email moved to {destination_folder}",
            "oldMessageId": message_id,
            "newMessageId": response.get("id"),
        }
