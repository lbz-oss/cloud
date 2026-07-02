"""用户相关 Pydantic 模型"""

from datetime import datetime
from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    id: int
    username: str
    email: str | None = None
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdateRequest(BaseModel):
    email: str | None = Field(None, max_length=100, description="邮箱")
