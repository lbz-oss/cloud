"""资料相关 Pydantic 模型"""

from datetime import datetime
from pydantic import BaseModel, Field


class MaterialCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="资料标题")
    description: str | None = Field(None, description="资料描述")


class MaterialResponse(BaseModel):
    id: int
    title: str
    description: str | None = None
    file_url: str
    file_size: int | None = None
    download_count: int = 0
    uploader_id: int
    uploader_name: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialListResponse(BaseModel):
    items: list[MaterialResponse]
    total: int
    page: int
    size: int


class DownloadResponse(BaseModel):
    download_count: int
