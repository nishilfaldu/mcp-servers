"""
Search emails in Outlook.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class SearchEmailsTool(BaseTool):
    """Search for emails matching criteria."""

    name = "search_emails"
    description = "Search for emails using keywords, sender, date range, or other criteria"
    category = "emails"

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "query" not in args:
            raise ValueError("'query' is required")

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Search emails.

        Args:
            ctx.args.query: Search query string (searches subject, body, sender)
            ctx.args.from: Filter by sender email address (optional)
            ctx.args.hasAttachments: Filter by attachment presence (optional)
            ctx.args.isRead: Filter by read status (optional)
            ctx.args.folder: Search in specific folder (default: searches all)
            ctx.args.maxResults: Maximum number of results (default: 50)

        Returns:
            Dictionary with matching emails and metadata
        """
        query = ctx.args["query"]
        from_address = ctx.args.get("from")
        has_attachments = ctx.args.get("hasAttachments")
        is_read = ctx.args.get("isRead")
        folder = ctx.args.get("folder")
        max_results = ctx.args.get("maxResults", 50)

        # Build filter conditions
        filters = []

        # Add search query
        if query:
            filters.append(f"(contains(subject, '{query}') or contains(body/content, '{query}'))")

        # Add sender filter
        if from_address:
            filters.append(f"from/emailAddress/address eq '{from_address}'")

        # Add attachment filter
        if has_attachments is not None:
            filters.append(f"hasAttachments eq {str(has_attachments).lower()}")

        # Add read status filter
        if is_read is not None:
            filters.append(f"isRead eq {str(is_read).lower()}")

        # Build query parameters
        params = {
            "$top": max_results,
            "$select": "id,subject,from,receivedDateTime,isRead,hasAttachments,bodyPreview",
            "$orderby": "receivedDateTime desc",
        }

        # Add filter if we have conditions
        if filters:
            params["$filter"] = " and ".join(filters)

        # Determine endpoint
        if folder:
            endpoint = f"/me/mailFolders/{folder}/messages"
        else:
            endpoint = "/me/messages"

        # Call Graph API
        response = await ctx.client.get(endpoint, params=params)

        emails = response.get("value", [])

        # Format email data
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
            "query": query,
        }
