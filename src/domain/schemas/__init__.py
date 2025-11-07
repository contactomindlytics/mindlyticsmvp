"""
Esquemas Pydantic v2 para el dominio.
"""

# Base schemas
from .base import (
    BaseCreateSchema,
    BaseReadSchema,
    BaseSchema,
    BaseUpdateSchema,
    CompanyOwnedSchema,
    TimestampSchema,
)

# Company schemas
from .company import (
    CompanyCreate,
    CompanyRead,
    CompanyReadWithStats,
    CompanyUpdate,
)

# User schemas
from .user import (
    UserCreate,
    UserRead,
    UserReadWithStats,
    UserUpdate,
)

# Project schemas
from .project import (
    ProjectCreate,
    ProjectRead,
    ProjectReadWithStats,
    ProjectUpdate,
)

# Task schemas
from .task import (
    TaskCreate,
    TaskRead,
    TaskReadWithRelations,
    TaskUpdate,
)

# Comment schemas
from .comment import (
    CommentCreate,
    CommentRead,
    CommentReadWithAuthor,
    CommentUpdate,
)

# AttachmentLink schemas
from .attachment_link import (
    AttachmentLinkCreate,
    AttachmentLinkRead,
    AttachmentLinkUpdate,
)

# IntegrationAccount schemas
from .integration_account import (
    IntegrationAccountCreate,
    IntegrationAccountRead,
    IntegrationAccountReadWithUser,
    IntegrationAccountUpdate,
)

# ChatMessage schemas
from .chat_message import (
    ChatMessageCreate,
    ChatMessageRead,
    ChatMessageReadWithUser,
    ChatMessageUpdate,
)

# AIRun schemas
from .ai_run import (
    AIRunCreate,
    AIRunRead,
    AIRunReadWithUser,
    AIRunUpdate,
)

# SyncJobLog schemas
from .sync_job_log import (
    SyncJobLogCreate,
    SyncJobLogRead,
    SyncJobLogReadWithDuration,
    SyncJobLogUpdate,
)

__all__ = [
    # Base
    "BaseCreateSchema",
    "BaseReadSchema",
    "BaseSchema",
    "BaseUpdateSchema",
    "CompanyOwnedSchema",
    "TimestampSchema",
    # Company
    "CompanyCreate",
    "CompanyRead",
    "CompanyReadWithStats",
    "CompanyUpdate",
    # User
    "UserCreate",
    "UserRead",
    "UserReadWithStats",
    "UserUpdate",
    # Project
    "ProjectCreate",
    "ProjectRead",
    "ProjectReadWithStats",
    "ProjectUpdate",
    # Task
    "TaskCreate",
    "TaskRead",
    "TaskReadWithRelations",
    "TaskUpdate",
    # Comment
    "CommentCreate",
    "CommentRead",
    "CommentReadWithAuthor",
    "CommentUpdate",
    # AttachmentLink
    "AttachmentLinkCreate",
    "AttachmentLinkRead",
    "AttachmentLinkUpdate",
    # IntegrationAccount
    "IntegrationAccountCreate",
    "IntegrationAccountRead",
    "IntegrationAccountReadWithUser",
    "IntegrationAccountUpdate",
    # ChatMessage
    "ChatMessageCreate",
    "ChatMessageRead",
    "ChatMessageReadWithUser",
    "ChatMessageUpdate",
    # AIRun
    "AIRunCreate",
    "AIRunRead",
    "AIRunReadWithUser",
    "AIRunUpdate",
    # SyncJobLog
    "SyncJobLogCreate",
    "SyncJobLogRead",
    "SyncJobLogReadWithDuration",
    "SyncJobLogUpdate",
]