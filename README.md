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
- 项目管理接口：http://localhost:8000/api/projects
- 接口管理接口：http://localhost:8000/api/endpoints
- 接口调试接口：http://localhost:8000/api/debug/send
- 测试用例接口：http://localhost:8000/api/testcases
- 环境管理接口：http://localhost:8000/api/environments
- 环境变量接口：http://localhost:8000/api/environment-variables
- 参数提取接口：http://localhost:8000/api/extractions
- 测试集合接口：http://localhost:8000/api/collections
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

## 第二阶段已完成

- 完成项目管理模块后端分层：
  - `Project` Model
  - `ProjectCreate`、`ProjectUpdate`、`ProjectRead`、`ProjectListData` Schema
  - CRUD 数据访问层
  - Service 业务层
  - Router 接口层
- 支持项目管理接口：
  - `GET /api/projects` 获取项目列表，支持 `name` 模糊搜索、`page` / `page_size` 分页
  - `GET /api/projects/{id}` 获取项目详情
  - `POST /api/projects` 创建项目
  - `PUT /api/projects/{id}` 更新项目
  - `DELETE /api/projects/{id}` 删除项目
- 保留兼容路径：`/api/v1/projects`
- 查询不存在项目时返回明确业务错误
- 项目名称必填，并过滤纯空格名称
- 启动时兼容第一阶段旧 `projects` 表结构，自动补充 `owner`、`status` 字段
- 完成前端项目管理页面：
  - 项目列表表格
  - 项目名称搜索
  - 新建项目
  - 编辑项目
  - 删除二次确认
  - 详情 Drawer
  - 分页和 loading 状态
- 新增 `projectApi`，完成前后端接口调用封装

## 第三阶段已完成

- 完成接口管理模块后端分层：
  - `ApiEndpoint` Model
  - `ApiEndpointCreate`、`ApiEndpointUpdate`、`ApiEndpointRead`、`ApiEndpointListData` Schema
  - CRUD 数据访问层
  - Service 业务层
  - Router 接口层
- 支持接口管理 API：
  - `GET /api/endpoints` 获取接口列表
  - `GET /api/endpoints/{id}` 获取接口详情
  - `POST /api/endpoints` 创建接口
  - `PUT /api/endpoints/{id}` 更新接口
  - `DELETE /api/endpoints/{id}` 删除接口
- 查询能力：
  - 按 `project_id` 查询
  - 按 `name` 模糊搜索
  - 按 `method` 过滤
  - 按 `module` 模糊搜索
  - `page` / `page_size` 分页
- 校验能力：
  - `project_id` 必填且项目必须存在
  - `name` 必填
  - `method` 限制为 `GET` / `POST` / `PUT` / `DELETE` / `PATCH`
  - `path` 必填
  - 查询不存在接口时返回明确业务错误
- 保留兼容路径：`/api/v1/endpoints`
- 启动时兼容第一阶段旧 `api_endpoints` 表结构，自动补充 `module`、`url`、`content_type` 字段
- 完成前端接口管理页面：
  - 接口列表表格
  - 项目筛选下拉框
  - 接口名称搜索
  - Method 筛选
  - Module 筛选
  - 新建接口
  - 编辑接口
  - 删除二次确认
  - 详情 Drawer
  - 分页和 loading 状态
  - Headers / Query Params / Body JSON 文本输入与提交前校验
- 新增 `endpointApi`，完成接口管理前后端调用封装

## 第四阶段已完成

- 新增接口调试 Debug 模块：
  - `POST /api/debug/send`
  - 兼容路径：`POST /api/v1/debug/send`
- 后端使用 `httpx` 发送真实 HTTP 请求。
- 支持请求方法：
  - `GET`
  - `POST`
  - `PUT`
  - `DELETE`
  - `PATCH`
- 支持：
  - Headers
  - Query Params
  - JSON Body
  - Form Body
  - Raw Body
  - Timeout，默认 30 秒
- 统一返回调试结果：
  - `success`
  - `status_code`
  - `elapsed_time`
  - `headers`
  - `body`
  - `error`
- 网络异常统一转换为响应数据中的 `error`：
  - DNS 错误
  - 连接失败
  - 超时
  - SSL / Transport 异常
- 前端新增 `ApiDebug` 页面：
  - 左侧请求配置
  - 右侧响应结果
  - Method / URL / Timeout
  - Headers 可编辑表格
  - Query Params 可编辑表格
  - Body raw JSON 文本区
  - Pretty / Minify / Clear
  - Send 发送按钮 loading，避免重复提交
  - Response Status、耗时、Headers、Body 展示
- `ApiList` 新增「调试」按钮，可将当前接口配置带入调试页面。
- 新增 `debugApi`，封装调试请求。

## 第五阶段已完成

- 新增测试用例模块：
  - `GET /api/testcases`
  - `GET /api/testcases/{id}`
  - `POST /api/testcases`
  - `PUT /api/testcases/{id}`
  - `DELETE /api/testcases/{id}`
  - `POST /api/testcases/{id}/execute`
- 完善 `test_cases` 表结构：
  - `project_id`
  - `endpoint_id`
  - `name`
  - `description`
  - `headers`
  - `query_params`
  - `body`
  - `enabled`
  - `created_at`
  - `updated_at`
- 新增 `assertions` 表：
  - `case_id`
  - `type`
  - `operator`
  - `expression`
  - `expected`
  - `enabled`
- 引入 Repository 分层：
  - 数据库操作进入 `repositories`
  - 业务编排进入 `services`
  - Router 只负责参数、调用 Service、返回统一响应
- 新增 Assertion Engine：
  - `BaseAssertion`
  - `StatusCodeAssertion`
  - `JsonPathAssertion`
  - `ContainsAssertion`
  - `ResponseTimeAssertion`
  - `AssertionEngine` 注册器自动分发
- 支持断言：
  - HTTP Status Code
  - JSONPath，支持基础表达式如 `$.code`、`$.data.id`、`$.data.items[0].id`
  - Response Contains
  - Response Time
- 执行测试用例时：
  - 读取 TestCase 和 Endpoint
  - 合并 Endpoint 与 TestCase 请求数据
  - 调用 Debug Service 发送请求
  - 调用 Assertion Engine 执行断言
  - 返回响应、断言结果、Passed / Failed 汇总
- 前端完成 `CaseList` 页面：
  - 用例列表
  - 新增
  - 编辑
  - 删除
  - 查看详情
  - 执行
  - 动态添加断言
  - 执行结果 Drawer

## 第六阶段已完成

- 完成 Environment 环境管理：
  - `GET /api/environments`
  - `POST /api/environments`
  - `PUT /api/environments/{id}`
  - `DELETE /api/environments/{id}`
- 完成 Environment Variable 环境变量管理：
  - `GET /api/environment-variables`
  - `POST /api/environment-variables`
  - `PUT /api/environment-variables/{id}`
  - `DELETE /api/environment-variables/{id}`
- 完成 Parameter Extraction 参数提取规则：
  - `GET /api/extractions`
  - `POST /api/extractions`
  - `PUT /api/extractions/{id}`
  - `DELETE /api/extractions/{id}`
- 新增数据表：
  - `environment_variables`
  - `extractions`
- 完善 `environments` 表字段：
  - `project_id`
  - `name`
  - `base_url`
  - `description`
  - `enabled`
- 新增 `VariableResolver`：
  - 支持扫描 URL、Headers、Query Params、Body
  - 支持 `{{token}}`、`{{userId}}`、`{{baseUrl}}`
  - 预留 Environment Variable、Runtime Variable、System Variable 来源
  - 当前系统变量支持 `{{timestamp}}`、`{{uuid}}`
- 新增 `ParameterExtractionService`：
  - 测试用例执行后按 JSONPath 从响应体提取数据
  - 自动写入当前执行环境变量
  - 下一接口可通过 `{{variableName}}` 引用
- 更新 TestCase 执行流程：
  - 读取 TestCase
  - 读取 Environment 和 Environment Variables
  - Variable Resolver 替换变量
  - 调用 Debug Service
  - Parameter Extraction 保存变量
  - Assertion Engine 执行断言
  - 返回 PASS / FAIL 和提取变量
- 前端完成 Environment 页面：
  - 环境列表
  - 新增环境
  - 编辑环境
  - 删除环境
  - 环境变量 Drawer 管理
- 前端 TestCase 编辑新增 Extractions 动态配置。
 - 前端 TestCase 执行支持选择执行环境。

## 第七阶段已完成

- 完成 Collection 测试集合模块：
  - `GET /api/collections`
  - `GET /api/collections/{id}`
  - `POST /api/collections`
  - `PUT /api/collections/{id}`
  - `DELETE /api/collections/{id}`
  - `POST /api/collections/{id}/run`
- 完善 `collections` 表结构：
  - `project_id`
  - `name`
  - `description`
  - `enabled`
- 新增 `collection_cases` 表：
  - `collection_id`
  - `case_id`
  - `execution_order`
  - `enabled`
- 新增 Execution Engine：
  - `ExecutionContext`
  - `CaseExecutor`
  - `ExecutionEngine`
  - `ExecutionConfig`
  - `CaseResult`
  - `CollectionResult`
- 支持多个 TestCase 按 `execution_order` 顺序执行。
- 支持执行配置：
  - `continue_on_failure`
  - 预留 `retry_count`
  - 预留 `parallel`
  - 预留 `timeout`
- 前端完成 Collection 页面：
  - 集合列表
  - 新增
  - 编辑
  - 删除
  - 查看详情
  - 选择多个 TestCase
  - 上移 / 下移调整执行顺序
  - Run 执行集合
  - 展示 Collection Summary 和每个 CaseResult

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

第二阶段项目管理接口验证：

```bash
curl "http://localhost:8000/api/projects?page=1&page_size=10"
```

创建项目：

```bash
curl -X POST "http://localhost:8000/api/projects" \
  -H "Content-Type: application/json" \
  -d '{"name":"接口自动化平台","description":"学习测试开发项目","owner":"Vicky","status":"active"}'
```

前端验证：

1. 打开 http://localhost 或本地开发地址 http://localhost:5173
2. 进入「项目管理」
3. 新建项目
4. 搜索项目名称
5. 查看详情
6. 编辑项目
7. 删除项目并确认列表刷新

第三阶段接口管理接口验证：

```bash
curl "http://localhost:8000/api/endpoints?page=1&page_size=10"
```

创建接口前需要先存在项目。假设项目 ID 为 `1`，可以执行：

```bash
curl -X POST "http://localhost:8000/api/endpoints" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "module": "用户模块",
    "name": "查询用户列表",
    "method": "GET",
    "path": "/api/users",
    "url": "https://example.com/api/users",
    "headers": {},
    "query_params": {"page": 1},
    "body": {},
    "content_type": "application/json",
    "description": "分页查询用户列表",
    "status": "active"
  }'
```

接口管理前端验证：

1. 打开 http://localhost 或本地开发地址 http://localhost:5173
2. 先在「项目管理」创建一个项目
3. 进入「接口管理」
4. 新建接口，选择所属项目并填写 Method、Path、JSON 字段
5. 搜索接口名称、筛选项目、筛选 Method、筛选模块
6. 查看详情
7. 编辑接口
8. 删除接口并确认列表刷新

第四阶段接口调试验证：

```bash
curl -X POST "http://localhost:8000/api/debug/send" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "method": "GET",
    "url": "https://httpbin.org/get",
    "headers": {},
    "query_params": {"hello": "world"},
    "body": {},
    "body_type": "json",
    "timeout": 30
  }'
```

前端调试验证：

1. 打开 http://localhost 或本地开发地址 http://localhost:5173
2. 进入「项目管理」创建项目
3. 进入「接口管理」创建一个接口，建议 URL 填写 `https://httpbin.org/get`
4. 点击接口列表中的「调试」
5. 在「接口调试」页检查 Method、URL、Headers、Query Params、Body 是否已带入
6. 点击 Send
7. 检查右侧是否展示 HTTP Status、耗时、Response Headers、Response Body
8. 尝试错误 URL、超短 Timeout，确认错误提示是否明显

第五阶段测试用例验证：

```bash
curl -X POST "http://localhost:8000/api/testcases" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "endpoint_id": 1,
    "name": "查询用户列表成功",
    "description": "验证查询用户列表接口",
    "headers": {},
    "query_params": {"hello": "world"},
    "body": {},
    "enabled": true,
    "assertions": [
      {"type": "status_code", "operator": "==", "expression": null, "expected": "200", "enabled": true},
      {"type": "jsonpath", "operator": "exists", "expression": "$.args", "expected": null, "enabled": true},
      {"type": "contains", "operator": "contains", "expression": null, "expected": "world", "enabled": true},
      {"type": "response_time", "operator": "<", "expression": null, "expected": "3000", "enabled": true}
    ]
  }'
```

执行测试用例：

```bash
curl -X POST "http://localhost:8000/api/testcases/1/execute"
```

前端用例验证：

1. 创建项目
2. 创建接口，建议 URL 填写 `https://httpbin.org/get`
3. 进入「用例管理」
4. 新建用例，选择项目和接口
5. 填写 Headers / Query Params / Body JSON
6. 动态新增断言
7. 保存用例
8. 点击「执行」
9. 检查执行结果中的 HTTP Status、Elapsed Time、Response、Assertion Result、Overall Result

第六阶段环境变量和参数提取验证：

1. 在「环境管理」创建一个环境，例如：
   - Name: 测试环境
   - Base URL: `https://httpbin.org`
2. 在该环境下新增变量：
   - Key: `token`
   - Value: `demo-token`
3. 在「接口管理」创建接口：
   - Method: `GET`
   - Path: `/get`
   - Headers: `{"Authorization":"Bearer {{token}}"}`
4. 在「用例管理」创建用例：
   - Query Params: `{"userId":"{{uuid}}"}`
   - Extraction: `$.args.userId` 保存为 `userId`
5. 执行用例时选择「测试环境」
6. 检查执行结果：
   - 请求变量被替换
   - `Extracted Variables` 展示 `userId`
   - 环境变量列表中保存了提取出来的 `userId`

API 验证示例：

```bash
curl -X POST "http://localhost:8000/api/environments" \
  -H "Content-Type: application/json" \
  -d '{"project_id":1,"name":"测试环境","base_url":"https://httpbin.org","description":"本地验证环境","enabled":true}'

curl -X POST "http://localhost:8000/api/environment-variables" \
  -H "Content-Type: application/json" \
  -d '{"environment_id":1,"key":"token","value":"demo-token","description":"登录 token","enabled":true}'

curl -X POST "http://localhost:8000/api/testcases/1/execute?environment_id=1"
```

第七阶段测试集合验证：

```bash
curl -X POST "http://localhost:8000/api/collections" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "name": "登录后查询用户集合",
    "description": "验证多个接口顺序执行",
    "enabled": true,
    "cases": [
      {"case_id": 1, "execution_order": 1, "enabled": true},
      {"case_id": 2, "execution_order": 2, "enabled": true}
    ]
  }'

curl -X POST "http://localhost:8000/api/collections/1/run?environment_id=1&continue_on_failure=false"
```

前端集合验证：

1. 先创建项目、环境、接口、测试用例
2. 进入「测试集合」
3. 新建集合，选择多个 TestCase
4. 使用上移 / 下移调整执行顺序
5. 保存集合
6. 选择执行环境
7. 点击 Run
8. 查看 Collection Summary：
   - Total Cases
   - Passed Cases
   - Failed Cases
   - Duration
   - 每条 Case 的 PASS / FAIL、耗时、HTTP Status

## 当前目录结构

```text
apiautoplatform/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/
│   │   ├── core/
│   │   ├── crud/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   └── assertion_engine/
│   │   │   └── variable/
│   │   │   └── execution/
│   │   ├── utils/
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
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

如果你已经在第一阶段启动过 MySQL 并保留了旧数据卷，本阶段会在后端启动时自动为 `projects` 表补充 `owner` 和 `status` 字段。后续正式项目建议引入 Alembic 管理数据库迁移。

## 下一阶段计划

- 用户注册、登录、JWT 鉴权和权限控制
- 环境管理 CRUD
- 测试用例编排与断言模型
- 将接口调试结果保存为测试用例
- 测试集合执行流程
- 测试报告落库与可视化
- Redis 接入任务状态缓存
- Alembic 数据库迁移管理
- Pytest、httpx、前端组件测试与接口测试覆盖
## 第八阶段：Execution History + Test Report + Dashboard

本阶段在第七阶段 Collection 执行能力之上，新增执行历史持久化、测试报告详情、执行结果可视化统计和 Dashboard 概览。

### 新增后端能力

- 新增报告三层数据模型：
  - `test_reports`：一次 Collection 执行的汇总信息
  - `test_report_cases`：每个 TestCase 的执行结果快照
  - `test_report_assertions`：每条 Assertion 的执行结果快照
- 新增 Report 分层代码：
  - `models/test_report.py`
  - `schemas/report.py`
  - `repositories/report_repository.py`
  - `services/report_service.py`
  - `api/v1/endpoints/reports.py`
- 新增 Dashboard 分层代码：
  - `schemas/dashboard.py`
  - `repositories/dashboard_repository.py`
  - `services/dashboard_service.py`
  - `api/v1/endpoints/dashboard.py`
- 增强 `POST /api/collections/{id}/run`：
  - Collection 执行结束后自动保存报告
  - 保存 case result 和 assertion result
  - 返回原有 CollectionResult 结构，并追加 `report_id`
- 新增接口：
  - `GET /api/reports`
  - `GET /api/reports/{id}`
  - `DELETE /api/reports/{id}`
  - `GET /api/dashboard/summary`

### 新增前端能力

- 完善 Dashboard 首页：项目、接口、用例、集合、报告总数，最近一次通过率和最近执行记录。
- 完善 ReportList 页面：报告列表、项目筛选、集合筛选、状态筛选、分页、删除、详情 Drawer。
- 报告详情展示：基本信息、Case Result、Assertion Result、Response Headers、Response Body。
- Collection Run 成功后会提示已生成报告，并提供“查看报告”入口。
- 新增 `reportApi` 和 `dashboardApi`。

### 第八阶段本地验证

后端启动后可验证：

```bash
curl "http://localhost:8000/api/dashboard/summary"
curl "http://localhost:8000/api/reports?page=1&page_size=10"
curl -X POST "http://localhost:8000/api/collections/1/run?environment_id=1&continue_on_failure=false"
curl "http://localhost:8000/api/reports/1"
```

前端验证：

1. 启动后端和前端。
2. 创建 Project、Endpoint、TestCase、Environment、Collection。
3. 进入“测试集合”，选择环境后点击 Run。
4. 确认执行结果 Drawer 中出现 Report ID 和“查看报告”按钮。
5. 进入“测试报告”，查看报告列表、筛选、详情、删除。
6. 进入 Dashboard，确认统计卡片和最近执行记录正常展示。

### 当前环境验证说明

当前公司电脑仍无法运行 Python 和 Docker，因此后端启动、MySQL 建表、Docker Compose 联调需要在个人电脑验证。本仓库当前仍以静态检查和前端构建作为本机验证方式：

```bash
cd frontend
npm run build

cd ..
git diff --check
```

个人电脑完整验证建议：

```bash
cp .env.example .env
docker compose up --build
```

访问：

- 前端：http://localhost
- 后端健康检查：http://localhost:8000/health
- Swagger：http://localhost:8000/docs
- Dashboard Summary：http://localhost:8000/api/dashboard/summary
- Reports API：http://localhost:8000/api/reports

## 第九阶段建议

建议第九阶段开发 Hook + 前后置处理能力，为测试执行链路增加 TestCase/Collection 前置与后置 Hook、请求前变量准备、响应后清理或二次提取、失败后处理策略，为后续 Script Engine、CI/CD、定时任务打基础。

## 第九阶段：Hook + Script Engine

本阶段新增安全 Hook 能力，用于在 Collection 和 TestCase 执行前后扩展动作。当前阶段只支持 builtin actions，不执行任意 Python、Shell 或 JavaScript 用户脚本。

### 新增后端能力

- 新增数据表：
  - `hooks`
  - `hook_logs`
- 新增 Hook CRUD API：
  - `GET /api/hooks`
  - `GET /api/hooks/{id}`
  - `POST /api/hooks`
  - `PUT /api/hooks/{id}`
  - `DELETE /api/hooks/{id}`
- 新增 Hook 执行架构：
  - `services/hooks/base.py`
  - `services/hooks/builtins.py`
  - `services/hooks/script_engine.py`
  - `services/hooks/hook_manager.py`
- 支持 Hook Scope：
  - `collection`
  - `testcase`
- 支持 Hook Type：
  - `pre`
  - `post`
- 支持 Script Type：
  - `builtin`
  - `javascript_placeholder`
  - `python_placeholder`
- builtin actions：
  - `set_variable`
  - `remove_variable`
  - `clear_runtime_variables`
  - `generate_uuid`
  - `generate_timestamp`
  - `log`

### Hook 执行顺序

Collection 执行流程更新为：

```text
Collection Pre Hook
Case Pre Hook
Case Execute
Case Post Hook
Next Case...
Collection Post Hook
Persist Report
Persist Hook Logs
```

Hook 修改的是 `ExecutionContext.runtime_variables`。这些变量会进入 `VariableResolver`，因此后续 TestCase 可以直接使用 `{{token}}`、`{{requestId}}` 等变量。

### 安全设计

- `builtin` 只执行白名单动作。
- `javascript_placeholder` 和 `python_placeholder` 只返回预留提示，不执行脚本。
- `script_content` 必须是 JSON object。
- 未知 builtin action 会返回明确失败信息，并写入 Hook Result / Hook Log。
- Hook 失败不会执行任意外部命令，也不会运行用户输入代码。

### 新增前端能力

- 新增 Hook 管理页面。
- 支持 Hook 列表、新增、编辑、删除、启用/禁用。
- 支持 Project、Scope Type、Hook Type 筛选。
- 支持选择 Collection 或 TestCase 作为 Scope。
- Script Content 使用 JSON TextArea，并在提交前校验合法 JSON。
- Collection Run 结果展示 Hook Results。
- Report Detail 展示 Hook Logs。

### 第九阶段验证

```bash
cd frontend
npm.cmd run build

cd ..
git diff --check
py -c "import compileall; raise SystemExit(0 if compileall.compile_dir('backend/app', quiet=1) else 1)"
```

后端启动后可验证：

```bash
curl -X POST "http://localhost:8000/api/hooks" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "scope_type": "collection",
    "scope_id": 1,
    "hook_type": "pre",
    "script_type": "builtin",
    "script_content": {"action": "set_variable", "key": "token", "value": "abc123"},
    "enabled": true
  }'

curl -X POST "http://localhost:8000/api/collections/1/run?environment_id=1&continue_on_failure=true"
curl "http://localhost:8000/api/reports/1"
```

前端验证：

1. 进入 Hook 管理。
2. 新增 Collection Pre Hook，例如 `set_variable`。
3. 在后续 TestCase 的 Headers、Query 或 Body 中使用 `{{token}}`。
4. 执行 Collection。
5. 检查 Collection Run 结果中的 Hook Results。
6. 打开测试报告详情，检查 Hook Logs。

## 第十阶段建议

建议第十阶段开发定时任务与异步执行队列：

- Celery / RQ / APScheduler 方案选型
- Collection 异步执行
- 执行状态轮询
- 定时任务 CRUD
- 失败重试策略
- Redis 任务状态缓存
- 为后续 CI/CD 和 Jenkins 集成做准备
## 第十阶段：RBAC + Scheduler + Worker + Execution Queue

本阶段将平台从“可执行自动化测试”推进到更企业级的任务治理能力，新增 RBAC 权限模型、任务调度、执行队列和 Worker 执行器。

### RBAC 权限模型

新增数据表：

- `roles`
- `permissions`
- `user_roles`
- `role_permissions`

默认角色设计：

- `Admin`：拥有全部资源的 `read/write/delete/execute`
- `Tester`：拥有测试相关资源的 `read/write/execute`
- `Viewer`：仅拥有 `read`

资源维度：

- `project`
- `api`
- `case`
- `collection`
- `report`
- `hook`
- `scheduler`

权限动作：

- `read`
- `write`
- `delete`
- `execute`

权限校验统一放在 `PermissionService`，Router 不写权限判断逻辑。当前 JWT 登录仍是预留状态，因此本阶段先完成 RBAC 数据模型、默认角色权限初始化和统一校验服务，后续接入 current_user 后即可启用。

### Scheduler / Queue / Worker 架构

执行链路：

```text
SchedulerService
  -> QueueService
    -> WorkerService
      -> ExecutionEngine
        -> ReportService
```

设计约束：

- Scheduler 不直接调用 ExecutionEngine。
- Scheduler 只扫描 Schedule 并创建 Queue Item。
- Worker 从 Queue 中取 Pending 任务执行。
- Worker 调用 ExecutionEngine 并生成 Report。
- Queue 负责记录 Pending / Running / Success / Failed / Canceled。

### 新增数据表

- `schedules`
  - `project_id`
  - `collection_id`
  - `cron_expression`
  - `enabled`
  - `last_run_time`
  - `next_run_time`
- `execution_queue`
  - `schedule_id`
  - `collection_id`
  - `status`
  - `retry_count`
  - `started_at`
  - `finished_at`

### 新增后端接口

Schedule：

- `GET /api/schedules`
- `GET /api/schedules/{id}`
- `POST /api/schedules`
- `PUT /api/schedules/{id}`
- `DELETE /api/schedules/{id}`
- `POST /api/schedules/run-pending`

Queue：

- `GET /api/queues`
- `GET /api/queues/{id}`
- `POST /api/queues/process-next`

### 新增前端页面

- Schedule 任务调度页面：新增、编辑、删除、启用/停用、Run Pending。
- Execution Queue 执行队列页面：状态筛选、查看详情、Process Next。
- Dashboard 增强：今日执行次数、今日失败次数、等待队列数量、运行中数量。

### 当前阶段验证

```bash
cd frontend
npm.cmd run build

cd ..
git diff --check
py -c "import compileall; raise SystemExit(0 if compileall.compile_dir('backend/app', quiet=1) else 1)"
```

个人电脑启动后可验证：

```bash
curl "http://localhost:8000/api/schedules?page=1&page_size=10"
curl -X POST "http://localhost:8000/api/schedules/run-pending"
curl "http://localhost:8000/api/queues?page=1&page_size=10"
curl -X POST "http://localhost:8000/api/queues/process-next"
curl "http://localhost:8000/api/dashboard/summary"
```

### 后续扩展预留

当前 Scheduler 使用 `run_pending()` 接口模拟扫描，下一步可接入 APScheduler、Celery、Redis Queue、RabbitMQ、GitHub Actions、Jenkins、Webhook、Slack、企业微信、钉钉。
