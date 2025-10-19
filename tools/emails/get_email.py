"""
Get full email details in Outlook.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class GetEmailTool(BaseTool):
    """Get full details of a specific email."""

    name = "get_email"
    description = "Get full details of a specific email including body, attachments, etc."
    category = "emails"

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "messageId" not in args:
            raise ValueError("'messageId' is required")

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Get email details.

        Args:
            ctx.args.messageId: ID of the message to retrieve
            ctx.args.includeAttachments: Include attachment metadata (default: true)

        Returns:
            Dictionary with full email details
        """
        message_id = ctx.args["messageId"]
        include_attachments = ctx.args.get("includeAttachments", True)

        # Get the full message
        response = await ctx.client.get(f"/me/messages/{message_id}")

        # Format the response
        email_data = {
            "id": response.get("id"),
            "subject": response.get("subject"),
            "from": {
                "address": response.get("from", {}).get("emailAddress", {}).get("address"),
                "name": response.get("from", {}).get("emailAddress", {}).get("name"),
            },
            "to": [
                {
                    "address": recipient.get("emailAddress", {}).get("address"),
                    "name": recipient.get("emailAddress", {}).get("name"),
                }
                for recipient in response.get("toRecipients", [])
            ],
            "cc": [
                {
                    "address": recipient.get("emailAddress", {}).get("address"),
                    "name": recipient.get("emailAddress", {}).get("name"),
                }
                for recipient in response.get("ccRecipients", [])
            ],
            "bcc": [
                {
                    "address": recipient.get("emailAddress", {}).get("address"),
                    "name": recipient.get("emailAddress", {}).get("name"),
                }
                for recipient in response.get("bccRecipients", [])
            ],
            "receivedAt": response.get("receivedDateTime"),
            "sentAt": response.get("sentDateTime"),
            "isRead": response.get("isRead"),
            "hasAttachments": response.get("hasAttachments"),
            "importance": response.get("importance"),
            "body": {
                "contentType": response.get("body", {}).get("contentType"),
                "content": response.get("body", {}).get("content"),
            },
        }

        # Get attachments if requested
        if include_attachments and response.get("hasAttachments"):
            attachments_response = await ctx.client.get(
                f"/me/messages/{message_id}/attachments"
            )
            email_data["attachments"] = [
                {
                    "id": att.get("id"),
                    "name": att.get("name"),
                    "contentType": att.get("contentType"),
                    "size": att.get("size"),
                }
                for att in attachments_response.get("value", [])
            ]
        else:
            email_data["attachments"] = []

        return email_data
