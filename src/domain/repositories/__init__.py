"""
Repositorios para operaciones CRUD del dominio.
"""

# Base repositories
from .base import BaseRepository, CompanyOwnedRepository

# Specific repositories
from .ai_run import AIRunRepository, ai_run_repository
from .attachment_link import AttachmentLinkRepository, attachment_link_repository
from .chat_message import ChatMessageRepository, chat_message_repository
from .comment import CommentRepository, comment_repository
from .company import CompanyRepository, company_repository
from .integration_account import IntegrationAccountRepository, integration_account_repository
from .project import ProjectRepository, project_repository
from .sync_job_log import SyncJobLogRepository, sync_job_log_repository
from .task import TaskRepository, task_repository
from .user import UserRepository, user_repository

__all__ = [
    # Base
    "BaseRepository",
    "CompanyOwnedRepository",
    # Repository classes
    "AIRunRepository",
    "AttachmentLinkRepository",
    "ChatMessageRepository",
    "CommentRepository",
    "CompanyRepository",
    "IntegrationAccountRepository",
    "ProjectRepository",
    "SyncJobLogRepository",
    "TaskRepository",
    "UserRepository",
    # Repository instances
    "ai_run_repository",
    "attachment_link_repository",
    "chat_message_repository",
    "comment_repository",
    "company_repository",
    "integration_account_repository",
    "project_repository",
    "sync_job_log_repository",
    "task_repository",
    "user_repository",
]