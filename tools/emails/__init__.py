"""
Email management tools.
"""

from .list_emails import ListEmailsTool
from .send_email import SendEmailTool
from .reply_email import ReplyEmailTool
from .search_emails import SearchEmailsTool
from .delete_email import DeleteEmailTool
from .get_email import GetEmailTool
from .empty_inbox import EmptyInboxTool
from .mark_read import MarkReadTool
from .move_email import MoveEmailTool
from .list_folders import ListFoldersTool

__all__ = [
    "ListEmailsTool",
    "SendEmailTool",
    "ReplyEmailTool",
    "SearchEmailsTool",
    "DeleteEmailTool",
    "GetEmailTool",
    "EmptyInboxTool",
    "MarkReadTool",
    "MoveEmailTool",
    "ListFoldersTool",
]
