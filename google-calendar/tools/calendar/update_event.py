"""
Update an existing event in Google Calendar.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class UpdateEventTool(BaseTool):
    """Update an existing calendar event."""

    name = "update_event"
    description = "Update an existing event in Google Calendar"
    category = "calendar"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Update a calendar event.

        Args:
            ctx.args.calendarId: Calendar ID (default: "primary")
            ctx.args.eventId: Event ID (required)
            ctx.args.summary: New event title (optional)
            ctx.args.description: New event description (optional)
            ctx.args.location: New event location (optional)
            ctx.args.start: New start time (optional)
            ctx.args.end: New end time (optional)
            ctx.args.attendees: New list of attendee emails (optional)

        Returns:
            Updated event data
        """
        calendar_id = ctx.args.get("calendarId", "primary")
        event_id = ctx.args["eventId"]

        # Build update object with only provided fields
        updates = {}

        if "summary" in ctx.args:
            updates["summary"] = ctx.args["summary"]
        if "description" in ctx.args:
            updates["description"] = ctx.args["description"]
        if "location" in ctx.args:
            updates["location"] = ctx.args["location"]
        if "start" in ctx.args:
            updates["start"] = ctx.args["start"]
        if "end" in ctx.args:
            updates["end"] = ctx.args["end"]
        if "attendees" in ctx.args:
            updates["attendees"] = [
                {"email": email} for email in ctx.args["attendees"]
            ]

        # Update the event
        response = await ctx.client.patch(
            f"/calendars/{calendar_id}/events/{event_id}",
            data=updates
        )

        return {
            "success": True,
            "event": {
                "id": response.get("id"),
                "summary": response.get("summary"),
                "start": response.get("start"),
                "end": response.get("end"),
                "htmlLink": response.get("htmlLink"),
            }
        }

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "eventId" not in args:
            raise ValueError("'eventId' is required")
