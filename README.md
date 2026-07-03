# 企业级接口自动化测试平台

一个前后端分离的接口自动化测试平台项目，用于系统学习测试开发能力，也可作为测开面试项目持续迭代。第一阶段聚焦基础工程框架、数据库表结构、统一接口规范和容器化启动能力。

## 技术栈

前端：

- React
- TypeScript
- Vite
- Ant Design
- Axios
- React Router

后端：

- Python
- FastAPI
- SQLAlchemy
- MySQL
- Redis 预留
- JWT 登录预留
- Swagger/OpenAPI 文档

部署：

- Docker
- Docker Compose
- Nginx

## 目录结构

```text
apiautoplatform/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       └── router.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── exceptions.py
│   │   │   └── security.py
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── router/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## 本地开发启动

### 1. 准备环境变量

```bash
cp .env.example .env
```

如在本机直接启动后端，请把 `.env` 中的 `MYSQL_HOST` 改成你的本机 MySQL 地址，例如 `localhost`。

### 2. 启动后端

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Windows PowerShell 可使用：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端本地访问地址：

- http://localhost:5173

## Docker Compose 启动

复制环境变量示例后，一条命令启动 MySQL、Redis、后端和前端：

```bash
cp .env.example .env
docker compose up --build
```

服务地址：

- 前端：http://localhost
- 后端健康检查：http://localhost:8000/health
- 后端 API 健康检查：http://localhost:8000/api/v1/health
- Swagger 文档：http://localhost:8000/docs
- ReDoc 文档：http://localhost:8000/redoc
- MySQL：localhost:3306
- Redis：localhost:6379

## 数据库基础表

后端启动时会通过 SQLAlchemy 创建第一阶段基础表：

- `users` 用户表
- `projects` 项目表
- `environments` 环境表
- `api_endpoints` 接口表
- `test_cases` 测试用例表
- `collections` 测试集合表
- `test_reports` 测试报告表

## 第一阶段已完成

- 前端 React + TypeScript + Vite 工程搭建
- Ant Design 全局配置
- React Router 路由配置
- Axios 请求实例与 Token 请求头预留
- 基础后台 Layout 与菜单
- Dashboard、项目管理、接口管理、用例管理、测试集合、测试报告、环境管理占位页面
- FastAPI 后端工程搭建
- SQLAlchemy 与 MySQL 连接配置
- Redis 连接配置预留
- JWT Token 生成能力预留
- 统一返回格式 `ApiResponse`
- 统一异常处理
- `/health` 和 `/api/v1/health` 健康检查
- API v1 路由分层结构
- 7 张核心业务基础表结构
- backend、frontend Dockerfile
- MySQL、Redis、backend、frontend Docker Compose 编排

## 验证方式

启动后执行：

```bash
curl http://localhost:8000/health
```

期望返回：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "status": "ok"
  }
}
```

浏览器打开 http://localhost 或 http://localhost:5173，应能看到后台 Layout 和左侧菜单，并能切换各个占位页面。

## 下一阶段计划

- 用户注册、登录、JWT 鉴权和权限控制
- 项目管理 CRUD
- 环境管理 CRUD
- 接口管理 CRUD
- 测试用例编排与断言模型
- 测试集合执行流程
- 测试报告落库与可视化
- Redis 接入任务状态缓存
- Alembic 数据库迁移管理
- Pytest、httpx、前端组件测试与接口测试覆盖
