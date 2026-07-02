"""评论路由 —— 发表 / 树形列表 / 删除"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.comment import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentResponse

router = APIRouter()


def _build_comment_tree(comments: list[Comment]) -> list[CommentResponse]:
    """将扁平的评论列表转换为嵌套树结构"""
    # id → CommentResponse 映射
    node_map: dict[int, CommentResponse] = {}
    roots: list[CommentResponse] = []

    for c in comments:
        node = CommentResponse(
            id=c.id,
            content=c.content,
            user_id=c.user_id,
            username=c.user.username if c.user else None,
            material_id=c.material_id,
            parent_id=c.parent_id,
            created_at=c.created_at,
        )
        node_map[c.id] = node

    for c in comments:
        node = node_map[c.id]
        if c.parent_id and c.parent_id in node_map:
            node_map[c.parent_id].replies.append(node)
        else:
            roots.append(node)

    return roots


@router.get("/materials/{material_id}/comments", response_model=list[CommentResponse])
def list_comments(material_id: int, db: Session = Depends(get_db)):
    """获取某资料的评论树（含嵌套回复）"""
    comments = (
        db.query(Comment)
        .filter(Comment.material_id == material_id)
        .order_by(Comment.created_at.asc())
        .all()
    )
    return _build_comment_tree(comments)


@router.post("/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    body: CommentCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """发表评论或回复"""
    # 如果是回复，校验父评论存在且属于同一资料
    if body.parent_id:
        parent = db.query(Comment).filter(Comment.id == body.parent_id).first()
        if not parent:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="父评论不存在")
        if parent.material_id != body.material_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="父评论不属于该资料"
            )

    comment = Comment(
        content=body.content,
        user_id=int(current_user["sub"]),
        material_id=body.material_id,
        parent_id=body.parent_id,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)

    user = db.query(User).filter(User.id == comment.user_id).first()
    resp = CommentResponse.model_validate(comment)
    resp.username = user.username if user else None
    return resp


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除评论（本人或管理员可删）"""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="评论不存在")

    if comment.user_id != int(current_user["sub"]) and current_user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除")

    db.delete(comment)
    db.commit()
    return None
