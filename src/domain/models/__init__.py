"""
Modelos de dominio para MindLytics MVP.
"""

from .base import Base, BaseModel, CompanyOwnedModel, TimestampMixin, CompanyMixin
from .company import Company
from .user import User
from .project import Project
from .task import Task
from .comment import Comment
from .attachment_link import AttachmentLink
from .integration_account import IntegrationAccount
from .chat_message import ChatMessage
from .ai_run import AIRun
from .sync_job_log import SyncJobLog

__all__ = [
    # Base classes
    "Base",
    "BaseModel", 
    "CompanyOwnedModel",
    "TimestampMixin",
    "CompanyMixin",
    # Models
    "Company",
    "User",
    "Project", 
    "Task",
    "Comment",
    "AttachmentLink",
    "IntegrationAccount",
    "ChatMessage",
    "AIRun",
    "SyncJobLog",
]