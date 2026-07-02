"""数据库引擎与会话工厂（惰性初始化，避免导入时必须连库）"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

_engine = None
_SessionLocal = None


def _get_engine():
    """惰性创建引擎，只有首次访问数据库时才连接"""
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.database_url,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,       # 连接前检测可用性
            pool_recycle=3600,        # 每小时回收连接
            echo=False,
        )
    return _engine


def _get_session_local():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_get_engine())
    return _SessionLocal


def get_db():
    """FastAPI 依赖：每个请求获取一个数据库会话，请求结束后自动关闭"""
    db = _get_session_local()()
    try:
        yield db
    finally:
        db.close()
