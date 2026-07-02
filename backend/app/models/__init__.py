"""ORM 模型 —— 映射 course_share 数据库中已有的三张表"""

from app.models.user import User
from app.models.material import Material
from app.models.comment import Comment

__all__ = ["User", "Material", "Comment"]
