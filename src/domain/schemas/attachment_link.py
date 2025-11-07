"""
Esquemas para AttachmentLink.
"""

from pydantic import Field, HttpUrl

from .base import BaseCreateSchema, BaseUpdateSchema, CompanyOwnedSchema


class AttachmentLinkCreate(BaseCreateSchema):
    """Esquema para crear un enlace de adjunto."""
    
    company_id: int = Field(..., description="ID de la empresa")
    task_id: int = Field(..., description="ID de la tarea")
    url: HttpUrl = Field(..., description="URL del adjunto")
    source: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Fuente del adjunto (google_drive, dropbox, etc.)"
    )


class AttachmentLinkUpdate(BaseUpdateSchema):
    """Esquema para actualizar un enlace de adjunto."""
    
    url: HttpUrl = Field(..., description="URL del adjunto")
    source: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Fuente del adjunto"
    )


class AttachmentLinkRead(CompanyOwnedSchema):
    """Esquema para leer un enlace de adjunto."""
    
    task_id: int
    url: str
    source: str