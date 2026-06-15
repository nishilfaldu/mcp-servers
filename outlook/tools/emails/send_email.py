"""
Send emails via Outlook.
"""

from typing import Any, Dict, List, Optional
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class SendEmailTool(BaseTool):
    """Send a new email."""

    name = "send_email"
    description = "Send a new email to one or more recipients"
    category = "emails"

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "to" not in args:
            raise ValueError("'to' is required (email address or list of addresses)")
        if "subject" not in args:
            raise ValueError("'subject' is required")
        if "body" not in args:
            raise ValueError("'body' is required")

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Send a new email.

        Args:
            ctx.args.to: Recipient email address(es) - string or list of strings
            ctx.args.subject: Email subject
            ctx.args.body: Email body content
            ctx.args.cc: CC recipients (optional) - string or list of strings
            ctx.args.bcc: BCC recipients (optional) - string or list of strings
            ctx.args.bodyType: Body content type - "text" or "html" (default: "text")
            ctx.args.importance: Email importance - "low", "normal", "high" (default: "normal")

        Returns:
            Dictionary with success status and sent message ID
        """
        # Extract arguments
        to_recipients = ctx.args["to"]
        subject = ctx.args["subject"]
        body = ctx.args["body"]
        cc_recipients = ctx.args.get("cc", [])
        bcc_recipients = ctx.args.get("bcc", [])
        body_type = ctx.args.get("bodyType", "text")
        importance = ctx.args.get("importance", "normal")

        # Normalize recipients to lists
        if isinstance(to_recipients, str):
            to_recipients = [to_recipients]
        if isinstance(cc_recipients, str):
            cc_recipients = [cc_recipients]
        if isinstance(bcc_recipients, str):
            bcc_recipients = [bcc_recipients]

        # Build message object
        message = {
            "subject": subject,
            "importance": importance,
            "body": {
                "contentType": "HTML" if body_type == "html" else "Text",
                "content": body,
            },
            "toRecipients": [
                {"emailAddress": {"address": addr}} for addr in to_recipients
            ],
        }

        # Add CC if provided
        if cc_recipients:
            message["ccRecipients"] = [
                {"emailAddress": {"address": addr}} for addr in cc_recipients
            ]

        # Add BCC if provided
        if bcc_recipients:
            message["bccRecipients"] = [
                {"emailAddress": {"address": addr}} for addr in bcc_recipients
            ]

        # Send the email
        response = await ctx.client.post(
            "/me/sendMail",
            data={"message": message, "saveToSentItems": True}
        )

        return {
            "success": True,
            "message": "Email sent successfully",
            "recipients": {
                "to": to_recipients,
                "cc": cc_recipients,
                "bcc": bcc_recipients,
            },
        }
