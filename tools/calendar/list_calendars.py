"""
List available calendars from Google Calendar.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class ListCalendarsTool(BaseTool):
    """List available calendars."""

    name = "list_calendars"
    description = "List all calendars accessible to the user"
    category = "calendar"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        List available calendars.

        Args:
            ctx.args.showHidden: Include hidden calendars (default: false)
            ctx.args.showDeleted: Include deleted calendars (default: false)

        Returns:
            List of calendars
        """
        show_hidden = ctx.args.get("showHidden", False)
        show_deleted = ctx.args.get("showDeleted", False)

        # Build query parameters
        params = {
            "showHidden": show_hidden,
            "showDeleted": show_deleted,
        }

        # Call Calendar API
        response = await ctx.client.get(
            "/users/me/calendarList",
            params=params
        )

        calendars = response.get("items", [])

        # Format calendar data
        formatted_calendars = []
        for calendar in calendars:
            formatted_calendars.append({
                "id": calendar.get("id"),
                "summary": calendar.get("summary"),
                "description": calendar.get("description"),
                "timeZone": calendar.get("timeZone"),
                "primary": calendar.get("primary", False),
                "accessRole": calendar.get("accessRole"),
                "backgroundColor": calendar.get("backgroundColor"),
                "foregroundColor": calendar.get("foregroundColor"),
                "selected": calendar.get("selected", False),
            })

        return {
            "calendars": formatted_calendars,
            "total": len(formatted_calendars),
        }
