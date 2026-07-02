"""评论相关 Pydantic 模型"""

from datetime import datetime
from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, description="评论内容")
    material_id: int = Field(..., description="所属资料ID")
    parent_id: int | None = Field(None, description="父评论ID（回复时传入）")


class CommentResponse(BaseModel):
    id: int
    content: str
    user_id: int
    username: str | None = None
    material_id: int
    parent_id: int | None = None
    created_at: datetime
    replies: list["CommentResponse"] = []

    class Config:
        from_attributes = True
