"""
List emails from Outlook mailbox.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class ListEmailsTool(BaseTool):
    """List emails from a specific folder."""

    name = "list_emails"
    description = "List emails from a specific folder (inbox, sent, drafts, etc.)"
    category = "emails"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        List emails from specified folder.

        Args:
            ctx.args.folder: Folder name (inbox, sentitems, drafts, deleteditems, junkemail)
            ctx.args.maxResults: Maximum number of emails to return (default: 50)
            ctx.args.unreadOnly: Only return unread emails (default: false)

        Returns:
            Dictionary with emails list and metadata
        """
        folder = ctx.args.get("folder", "inbox")
        max_results = ctx.args.get("maxResults", 50)
        unread_only = ctx.args.get("unreadOnly", False)

        # Build query parameters
        params = {
            "$top": max_results,
            "$select": "id,subject,from,receivedDateTime,isRead,hasAttachments,bodyPreview",
            "$orderby": "receivedDateTime desc",
        }

        # Add filter for unread emails if specified
        if unread_only:
            params["$filter"] = "isRead eq false"

        # Call Graph API
        response = await ctx.client.get(
            f"/me/mailFolders/{folder}/messages",
            params=params
        )

        emails = response.get("value", [])

        # Format email data for easier consumption
        formatted_emails = []
        for email in emails:
            formatted_emails.append({
                "id": email.get("id"),
                "subject": email.get("subject"),
                "from": email.get("from", {}).get("emailAddress", {}).get("address"),
                "fromName": email.get("from", {}).get("emailAddress", {}).get("name"),
                "receivedAt": email.get("receivedDateTime"),
                "isRead": email.get("isRead"),
                "hasAttachments": email.get("hasAttachments"),
                "preview": email.get("bodyPreview"),
            })

        return {
            "emails": formatted_emails,
            "total": len(formatted_emails),
            "folder": folder,
        }
