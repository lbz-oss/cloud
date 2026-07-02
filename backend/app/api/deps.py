"""FastAPI 依赖注入：数据库会话、当前用户、管理员校验"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user, require_admin

# 重新导出，方便路由模块集中导入
__all__ = ["get_db", "get_current_user", "require_admin"]
