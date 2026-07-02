"""文件存储服务 —— 支持阿里云 OSS 与本地存储两种模式"""

import uuid
from datetime import datetime
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings


def _generate_object_key(original_filename: str) -> str:
    """生成唯一对象键：日期/随机名.扩展名"""
    date_str = datetime.now().strftime("%Y%m%d")
    ext = original_filename.rsplit(".", 1)[-1] if "." in original_filename else ""
    unique_name = f"{uuid.uuid4().hex}"
    return f"{date_str}/{unique_name}.{ext}" if ext else f"{date_str}/{unique_name}"


async def upload_to_oss(file: UploadFile) -> tuple[str, int]:
    """
    上传文件到阿里云 OSS 或本地存储（由 STORAGE_MODE 控制）。
    返回: (file_url, file_size)
    """
    contents = await file.read()
    file_size = len(contents)
    object_key = _generate_object_key(file.filename or "file")

    if settings.STORAGE_MODE == "oss":
        # ── 阿里云 OSS（延迟导入，本地开发无需安装 oss2） ──
        import oss2

        auth = oss2.Auth(settings.OSS_ACCESS_KEY_ID, settings.OSS_ACCESS_KEY_SECRET)
        bucket = oss2.Bucket(auth, settings.OSS_ENDPOINT, settings.OSS_BUCKET)
        bucket.put_object(object_key, contents)
        file_url = f"https://{settings.OSS_BUCKET}.{settings.OSS_ENDPOINT}/{object_key}"
    else:
        # ── 本地存储（开发用） ──
        backend_root = Path(__file__).resolve().parent.parent.parent
        upload_dir = backend_root / "uploads"
        date_str = datetime.now().strftime("%Y%m%d")
        target_dir = upload_dir / date_str
        target_dir.mkdir(parents=True, exist_ok=True)

        filename = object_key.split("/", 1)[1]  # 去掉日期前缀
        local_path = target_dir / filename
        local_path.write_bytes(contents)

        # 本地 URL：通过挂载的 /uploads 路由访问
        file_url = f"/uploads/{object_key}"

    return file_url, file_size
