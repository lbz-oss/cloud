"""FastAPI 应用入口 —— CORS、路由注册、静态文件挂载"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import auth, materials, comments, users

app = FastAPI(
    title="课程资料分享平台 API",
    description="基于 Vue3 + FastAPI 的课程资料分享平台后端",
    version="1.0.0",
)

# ── CORS 跨域（开发阶段允许所有来源） ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 注册路由 ──
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(materials.router, prefix="/api/materials", tags=["资料"])
app.include_router(comments.router, prefix="/api", tags=["评论"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])

# ── 本地开发：挂载 uploads 目录用于访问上传的文件 ──
uploads_dir = Path(__file__).resolve().parent.parent / "uploads"
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")


@app.get("/")
def root():
    return {"message": "课程资料分享平台 API 运行中", "version": "1.0.0"}
