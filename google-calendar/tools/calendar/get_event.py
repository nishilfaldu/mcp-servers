"""
Get a specific event from Google Calendar.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class GetEventTool(BaseTool):
    """Get details of a specific calendar event."""

    name = "get_event"
    description = "Get details of a specific event from Google Calendar"
    category = "calendar"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Get event details.

        Args:
            ctx.args.calendarId: Calendar ID (default: "primary")
            ctx.args.eventId: Event ID (required)

        Returns:
            Event details
        """
        calendar_id = ctx.args.get("calendarId", "primary")
        event_id = ctx.args["eventId"]

        # Get the event
        event = await ctx.client.get(
            f"/calendars/{calendar_id}/events/{event_id}"
        )

        # Format event data
        start = event.get("start", {})
        end = event.get("end", {})

        return {
            "event": {
                "id": event.get("id"),
                "summary": event.get("summary", "(No title)"),
                "description": event.get("description"),
                "location": event.get("location"),
                "start": start.get("dateTime") or start.get("date"),
                "end": end.get("dateTime") or end.get("date"),
                "isAllDay": "date" in start,
                "status": event.get("status"),
                "creator": event.get("creator", {}).get("email"),
                "organizer": event.get("organizer", {}).get("email"),
                "attendees": [
                    {
                        "email": attendee.get("email"),
                        "displayName": attendee.get("displayName"),
                        "responseStatus": attendee.get("responseStatus"),
                        "optional": attendee.get("optional", False),
                    }
                    for attendee in event.get("attendees", [])
                ],
                "htmlLink": event.get("htmlLink"),
                "hangoutLink": event.get("hangoutLink"),
                "created": event.get("created"),
                "updated": event.get("updated"),
            }
        }

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "eventId" not in args:
            raise ValueError("'eventId' is required")
