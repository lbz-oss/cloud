"""用户模型 —— 映射 users 表"""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="用户ID")
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="用户名")
    password: Mapped[str] = mapped_column(String(255), nullable=False, comment="密码（加密后）")
    email: Mapped[Optional[str]] = mapped_column(String(100), comment="邮箱")
    role: Mapped[str] = mapped_column(
        Enum("student", "admin"), default="student", comment="角色"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="注册时间"
    )

    # 关系
    materials: Mapped[list["Material"]] = relationship(
        back_populates="uploader", cascade="all, delete-orphan"
    )
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
