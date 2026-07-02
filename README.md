# 📚 课程资料分享平台

基于 **Vue3 + FastAPI** 的全栈课程资料分享平台。学生可以上传/搜索/下载课程资料，发表评论与回复；管理员可以管理用户和资料。

## 🚀 启动服务

### 方式一：Docker Compose（一键启动全部服务）

```bash
# 在项目根目录执行
docker-compose up -d
```

启动后访问：

| 服务 | 地址 |
|------|------|
| **前端页面** | http://localhost |
| 后端 API | http://localhost:8001 |
| Swagger 文档 | http://localhost:8001/docs |

> 使用本地 MySQL 容器：保持默认配置即可（自动建库建表）。
> 
> 使用云 RDS：修改 `docker-compose.yml` 中 backend 的 `DB_HOST` 环境变量，并注释掉 mysql 服务。

停止服务：

```bash
docker-compose down
```

### 方式二：手动启动（开发模式）

```bash
# ── 终端 1：启动后端 ──
cd backend
pip install -r requirements.txt          # 首次需安装依赖
cp .env.example .env                     # 首次需配置 .env（见下方说明）
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001

# ── 终端 2：启动前端 ──
cd frontend
npm install                              # 首次需安装依赖
npm run dev
```

启动后访问：

| 服务 | 地址 |
|------|------|
| **前端页面** | http://localhost:5174 |
| 后端 API | http://localhost:8001 |
| Swagger 文档 | http://localhost:8001/docs |

## ⚙️ 环境配置（手动启动必读）

编辑 `backend/.env`：

```env
# 数据库
DB_HOST=your-rds-host.mysql.cn-guangzhou.rds.aliyuncs.com
DB_PORT=3306
DB_USER=Admin2
DB_PASSWORD=YourPassword
DB_NAME=course_share

# JWT
JWT_SECRET_KEY=your-random-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440

# 存储：local（本地）或 oss（阿里云 OSS）
STORAGE_MODE=local
```

> 密码含特殊字符（如 `@`）会被自动 URL 编码，无需手动处理。

## 📦 环境要求

| 工具 | 版本 | 说明 |
|------|------|------|
| Docker | 20+ | 方式一需要 |
| Python | 3.11+ | 方式二需要 |
| Node.js | 18+ | 方式二需要 |
| MySQL | 8.0 | 手动安装或云 RDS |

## 🔑 创建管理员账号

```bash
cd backend
python -c "
from app.db.session import _get_session_local
from app.models.user import User
from app.core.security import hash_password

db = _get_session_local()()
admin = User(
    username='admin',
    password=hash_password('admin123'),
    email='admin@course-share.com',
    role='admin'
)
db.add(admin)
db.commit()
print('管理员账号创建成功: admin / admin123')
db.close()
"
```

## 📋 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 前端框架 | Vue 3 | 3.5 |
| 构建工具 | Vite + TypeScript | 5.4 / 5.6 |
| UI 组件库 | Element Plus | 2.14 |
| 状态管理 | Pinia | 2.3 |
| 路由 | Vue Router | 4.6 |
| HTTP 客户端 | Axios | 1.18 |
| 后端框架 | FastAPI | 0.136 |
| ORM | SQLAlchemy + PyMySQL | 2.0 / 1.2 |
| 认证 | python-jose (JWT) + bcrypt | 3.5 / 4.2 |
| 文件存储 | 阿里云 OSS / 本地存储 | — |
| 数据库 | MySQL 8.0 | — |

## 📁 项目结构

```
├── docker-compose.yml            # Docker 一键编排
├── backend/                      # FastAPI 后端
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env                      # 环境变量（不入 git）
│   └── app/
│       ├── main.py               # 入口：CORS、路由、静态文件
│       ├── core/                 # 配置 & 安全（JWT/bcrypt）
│       ├── db/                   # SQLAlchemy 引擎 & 会话
│       ├── models/               # ORM 模型（users/materials/comments）
│       ├── schemas/              # Pydantic 请求/响应模型
│       ├── services/             # OSS 上传服务
│       └── api/routes/           # 路由：auth/materials/comments/users
├── frontend/                     # Vue3 前端
│   ├── Dockerfile
│   ├── nginx.conf                # 生产 Nginx 配置
│   ├── vite.config.ts            # 开发代理配置
│   └── src/
│       ├── main.ts               # 入口
│       ├── App.vue               # 根组件（导航栏）
│       ├── router/index.ts       # 路由 & 守卫
│       ├── stores/auth.ts        # Pinia 认证状态
│       ├── api/                  # Axios 封装 & 接口
│       ├── views/                # 6 个页面
│       └── components/           # CommentTree 递归组件
└── 参考资料/
    └── init_database.sql         # 数据库建表脚本
```

## 📡 API 接口

### 认证
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/register` | 注册 |
| POST | `/api/auth/login` | 登录，返回 JWT |

### 资料
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/materials` | 上传（multipart: file + title + description） |
| GET | `/api/materials?page=1&size=10&keyword=` | 分页搜索 |
| GET | `/api/materials/{id}` | 详情 |
| POST | `/api/materials/{id}/download` | 下载计数 +1 |
| DELETE | `/api/materials/{id}` | 删除（本人/管理员） |

### 评论
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/materials/{id}/comments` | 评论树（嵌套回复） |
| POST | `/api/comments` | 发表评论/回复 |
| DELETE | `/api/comments/{id}` | 删除（本人/管理员） |

### 用户
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/users/me` | 当前用户信息 |
| PUT | `/api/users/me` | 更新个人信息 |
| GET | `/api/users` | 用户列表（仅管理员） |
| DELETE | `/api/users/{id}` | 删除用户（仅管理员） |

## 🖥 前端页面

| 路由 | 页面 | 说明 |
|------|------|------|
| `/` | 资料列表 | 卡片布局 + 搜索 + 分页 |
| `/login` | 登录 | 用户名 + 密码 |
| `/register` | 注册 | 新用户注册 |
| `/materials/:id` | 资料详情 | 下载 + 评论树 + 回复 |
| `/upload` | 上传资料 | 拖拽上传（需登录） |
| `/admin` | 管理后台 | 用户 & 资料管理（仅管理员） |

## ❓ 常见问题

**Q: 数据库密码含 `@` 等特殊字符报错？**
A: 已用 `quote_plus` 自动编码，直接填原始密码即可。

**Q: `bcrypt` 报 `password cannot be longer than 72 bytes`？**
A: 确保 `bcrypt==4.2.1`（非 5.x），`requirements.txt` 已固定版本。

**Q: 端口被占用？**
A: 修改 `backend/.env` 和 `frontend/vite.config.ts` 中的端口，保持代理目标一致。

**Q: Docker 启动后前端 404？**
A: 确保 `frontend/nginx.conf` 中 `try_files` 配置正确，SPA 路由需 fallback 到 `index.html`。

## License

MIT
