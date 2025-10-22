"""
Delete an event from Google Calendar.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class DeleteEventTool(BaseTool):
    """Delete a calendar event."""

    name = "delete_event"
    description = "Delete an event from Google Calendar"
    category = "calendar"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Delete a calendar event.

        Args:
            ctx.args.calendarId: Calendar ID (default: "primary")
            ctx.args.eventId: Event ID to delete (required)

        Returns:
            Success confirmation
        """
        calendar_id = ctx.args.get("calendarId", "primary")
        event_id = ctx.args["eventId"]

        # Delete the event
        await ctx.client.delete(
            f"/calendars/{calendar_id}/events/{event_id}"
        )

        return {
            "success": True,
            "message": f"Event {event_id} deleted successfully"
        }

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "eventId" not in args:
            raise ValueError("'eventId' is required")
