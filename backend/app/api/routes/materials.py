"""资料路由 —— 上传 / 分页列表 / 详情 / 下载计数 / 删除"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.models.material import Material
from app.models.user import User
from app.schemas.material import (
    MaterialCreate,
    MaterialResponse,
    MaterialListResponse,
    DownloadResponse,
)
from app.services.oss import upload_to_oss

router = APIRouter()


@router.post("", response_model=MaterialResponse, status_code=status.HTTP_201_CREATED)
async def upload_material(
    title: str = Form(..., description="资料标题"),
    description: str | None = Form(None, description="资料描述"),
    file: UploadFile = File(..., description="资料文件"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """上传资料：文件 → OSS/本地 → 数据库记录"""
    # 上传文件到存储服务
    file_url, file_size = await upload_to_oss(file)

    material = Material(
        title=title,
        description=description,
        file_url=file_url,
        file_size=file_size,
        uploader_id=int(current_user["sub"]),
    )
    db.add(material)
    db.commit()
    db.refresh(material)

    resp = MaterialResponse.model_validate(material)
    resp.uploader_name = current_user.get("username")
    return resp


@router.get("", response_model=MaterialListResponse)
def list_materials(
    page: int = 1,
    size: int = 10,
    keyword: str | None = None,
    db: Session = Depends(get_db),
):
    """分页搜索资料列表"""
    q = db.query(Material).join(User, Material.uploader_id == User.id)

    if keyword:
        like = f"%{keyword}%"
        q = q.filter(
            Material.title.like(like) | Material.description.like(like)
        )

    total = q.count()
    rows = (
        q.order_by(Material.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    items = []
    for m in rows:
        resp = MaterialResponse.model_validate(m)
        resp.uploader_name = m.uploader.username if m.uploader else None
        items.append(resp)

    return MaterialListResponse(items=items, total=total, page=page, size=size)


@router.get("/{material_id}", response_model=MaterialResponse)
def get_material(material_id: int, db: Session = Depends(get_db)):
    """获取资料详情"""
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资料不存在")

    resp = MaterialResponse.model_validate(material)
    resp.uploader_name = material.uploader.username if material.uploader else None
    return resp


@router.post("/{material_id}/download", response_model=DownloadResponse)
def increment_download(material_id: int, db: Session = Depends(get_db)):
    """下载计数 +1"""
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资料不存在")

    material.download_count += 1
    db.commit()
    return DownloadResponse(download_count=material.download_count)


@router.delete("/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_material(
    material_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除资料（上传者本人或管理员可删）"""
    material = db.query(Material).filter(Material.id == material_id).first()
    if not material:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="资料不存在")

    # 权限：本人或管理员
    if material.uploader_id != int(current_user["sub"]) and current_user.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除")

    db.delete(material)
    db.commit()
    return None
