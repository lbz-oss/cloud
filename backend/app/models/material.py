"""资料模型 —— 映射 materials 表"""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, Integer, BigInteger, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="资料ID")
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="资料标题")
    description: Mapped[Optional[str]] = mapped_column(Text, comment="资料描述")
    file_url: Mapped[str] = mapped_column(String(500), nullable=False, comment="OSS文件地址")
    file_size: Mapped[Optional[int]] = mapped_column(BigInteger, comment="文件大小(字节)")
    download_count: Mapped[int] = mapped_column(Integer, default=0, comment="下载次数")
    uploader_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), comment="上传者ID"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="上传时间"
    )

    # 关系
    uploader: Mapped["User"] = relationship(back_populates="materials")
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="material", cascade="all, delete-orphan"
    )
