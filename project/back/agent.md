# 后端开发规范与 AI Agent 协作指南（`agent.md`）

> **课题名称**：基于多源数据融合的TOPCon光伏电池工艺优化与EL缺陷检测系统设计与实现
> **适用范围**：`C:\Users\mcymn\Desktop\gradu\project\back` 目录下的全部后端服务、数据库脚本、AI 模型封装与测试代码。
> **强制性声明**：任何开发者与 AI 编码代理在新增或修改本目录代码前，**必须先阅读本文件及 `doc/` 知识库文档**，严格遵守架构边界、安全红线与中文注释规范。

---

## 一、项目概述与知识库索引

### 1.1 唯一业务与设计基准（SSOT）
- **核心方案文档**：`back/doc/系统功能与实现方案详述（供导师审阅）.md`
  - 凡涉及功能范围、7 个核心页面接口职责、10 张 PostgreSQL 数据表字段、17 维特征规范、5 维物理安全窗口、模型迭代微调逻辑及分页规则，**一律以 `back/doc/` 中的最新定稿为准**。
  - 若口头需求或历史文件与 `doc/` 冲突，先向项目负责人确认后再改动，不得自行扩缩范围。

### 1.2 离线实验素材索引与运行期解耦声明（只读，严禁修改）
- **Web 后端运行期完全动态解耦**：训练、迭代微调与推理的数据源一律来自 **PostgreSQL（所选 `batch_ids` 的工艺表与 EL 标注明细）+ MinIO / 本地写穿透缓存**，**严禁在运行期 `.env` 或业务代码中写死任何本地数据集路径**。
- **`../material/` 仅作离线实验脚本与初始种子素材**：跑论文对比/消融实验时，由独立离线脚本通过命令行参数 `--data` 显式传入路径；如需预置演示批次，通过页面上传或一次性种子导入脚本入库，**入库后系统完全脱离 `../material/` 独立运行**。

| 类别 | 相对路径（相对于 `back/`） | 说明与用途 |
| :--- | :--- | :--- |
| TOPCon 工艺数据主集 | `../material/01_TOPCon_405_Zhou2024/raw_data 11.30.xlsx` | **405 组真实器件 × 26 列**（17 维输入特征 + `Voc/Jsc/FF/Eff` + 文献出处），用于效率预测、插补对比、SHAP 与 IPSO 代理模型训练 |
| EL 目标检测主集 | `../material/03_PV_EL_Datasets/PVEL-AD/PVELAD-2021-Expanding/` | **11,937 张** EL 灰度图 + **11,936 份** YOLO 标签（19,819 个缺陷框，7 类含少数类 `star_crack` 541 框），按 `7:2:1` 分层划分 |
| EL 分类辅助集 | `../material/03_PV_EL_Datasets/elpv-dataset/` | **2,624 张** 300×300 EL 灰度图 + `labels.csv`，仅作跨源测试或演示补充 |
| 历史旧版参考文件 | `../material/02_TOPCon_Simulation_Spec/process_windows_spec.json` | **注意**：其中 `mqtt_library` / `opcua_library` 等字段属已废弃的旧方案遗留，**严禁引入 MQTT / OPC UA**；17 维特征与 5 维物理安全窗口一律以 `back/doc/` 为准 |

---

## 二、技术栈、Python 版本与现成中间件选型

### 2.1 Python 版本选型建议
- **强烈推荐：`Python 3.10`（或 `3.11`），使用本机已有 Conda 创建独立虚拟环境**（如 `conda create -n topcon python=3.10`）。
- **不建议继续使用 `Python 3.8` 的原因**：Python 3.8 已于 2024 年 10 月停止官方维护（EOL），新版 `PyTorch`、`Ultralytics YOLOv8`、`FastAPI` / `Pydantic v2`、`SHAP`、`scikit-learn` 与 `openpyxl` 已陆续放弃对 3.8 的预编译轮子支持，强行使用容易导致依赖解析死循环或编译报错。
- **本机硬件与环境实测**：
  - 已有 `conda 24.11.3`（默认 Python 3.12.7）及独立 `Python 3.10`；
  - 配备 **`NVIDIA GeForce RTX 4060 Laptop GPU`（8 GB 显存，驱动 552.22）**，可流畅支持本地 CUDA 推理、轻量化 `YOLOv8n` 训练与基于父权重的微调；
  - 暂未安装 Docker，本地开发期可直接安装运行原生 PostgreSQL（含 `pgvector`）/ Redis / MinIO 服务，后续部署推荐补齐 `docker-compose.yml` 一键拉起 `pgvector/pgvector:pg16` + Redis + MinIO。

### 2.2 现成基础设施中间件
| 中间件 | 推荐版本 | 项目职责 | 本机/部署建议 |
| :--- | :--- | :--- | :--- |
| **PostgreSQL** | `16 + pgvector` | 业务主库（**10 张核心表**：`users`、`sensor_thresholds`、`batches`、`batch_process_data`、`efficiency_predictions`、`optimization_tasks`、`el_inspection_records`、`model_registry`、`async_tasks`、`mcp_api_keys`）+ 原生 `JSONB` + `pgvector` 向量扩展（预留供后续相似案例/RAG 检索使用） | 推荐 Docker `pgvector/pgvector:pg16` 或本地 PostgreSQL 服务 |
| **Redis** | `7.x`（Windows 本地可用 `Memurai` 或 WSL2 Redis / Docker） | ① 缓存热点批次摘要与看板统计；② 缓存当前默认启用的效率与 EL 模型 ID；③ 维护后台异步任务的实时进度/阶段与取消标记 | 无 Docker 时优先用 WSL2 或 Windows 版 Redis/Memurai |
| **MinIO** | 最新稳定版单机版 | 非结构化对象存储：原始 EL 图 `el-images/{batch_id}/raw/`、检测标注图 `el-images/{batch_id}/annotated/`、模型权重 `models/efficiency/*.joblib` 与 `models/el/*.pt`（**必须与后端/训练服务同机或同内网部署，并配合本地写穿透缓存实现训练 0 重复拉取**） | Windows 下单个 `minio.exe` 即可启动，自带 Web 控制台（默认 `9001` 端口） |

### 2.3 现成 Python 生态组件（附 Java/Spring 类比，便于快速上手）
| 分层职责 | 选型组件 | Java / Spring 类比 | 选型理由 |
| :--- | :--- | :--- | :--- |
| Web 框架与文档 | `FastAPI` + `Uvicorn` | Spring Boot Web + OpenAPI | 性能高、原生类型校验，启动后自带 `/docs`（Swagger UI）调试界面 |
| 环境变量注入 | `pydantic-settings` + `python-dotenv` | `@ConfigurationProperties` + `application.yml` | 启动时自动读取 `.env` 并校验必填项与类型 |
| ORM 与数据库迁移 | `SQLAlchemy 2.0` + `psycopg[binary]`（或 `psycopg2-binary`）+ `pgvector` + `Alembic` | MyBatis-Plus / JPA + Flyway | 成熟稳定、原生支持 `JSONB` 与向量列，连接池与参数化防 SQL 注入 |
| 请求/响应校验 | `Pydantic v2` | Bean Validation / DTO | 自动完成 `.xlsx` 之外全部接口入参校验与出参序列化 |
| 对象存储客户端 | `minio` 官方 SDK | MinIO Java Client | 原生支持桶检查、文件上传下载与按页签发预签名 URL |
| 缓存与异步任务 | `redis-py` + **双线程池隔离**（I/O 池 `MINIO_UPLOAD_CONCURRENCY=8` + 计算/GPU 池 `ASYNC_MAX_WORKERS=1~2`） | RedisTemplate + 多线程池 `@Async` | ① I/O 池专责 MinIO 并发归档与回源拉取，避免阻塞请求；② 计算/GPU 池严格限流防 8 GB 显存发生 OOM；③ **规避 Celery 在 Windows 上的兼容坑**，后续 Linux 生产可平滑替换为 `ARQ` |
| 登录认证与密码 | `PyJWT` + `bcrypt` | Spring Security（简版）+ BCrypt | 满足简版账号认证：启动自动初始化 `.env` 指定的 `root` 管理员，管理员可新增/管理用户，不引入复杂 RBAC |
| 日志管理 | `loguru` | SLF4J + Logback | 零繁琐配置，自带文件轮转与异常堆栈高亮 |
| 表格解析 | `openpyxl` + `pandas` | EasyExcel | 1:1 对齐真实 `.xlsx` 模板表头与缺失值识别 |
| AI 与图像处理 | `scikit-learn`、`xgboost`、`lightgbm`、`shap`、`numpy`、`scipy`、`torch`、`ultralytics`、`opencv-python-headless`、`joblib` | — | 覆盖插补对比、四模型优选、SHAP 解释、IPSO 寻优与改进 YOLOv8n |

---

## 三、环境变量 `.env` 注入规范

1. **禁止硬编码**：任何数据库连接串、密码、Redis 地址、MinIO 密钥、桶名、JWT 密钥、数据集绝对路径、GPU/CPU 设备标识均**严禁**写死在业务代码中。
2. **统一入口**：所有环境变量必须经由 `app/core/config.py` 中基于 `pydantic_settings.BaseSettings` 的 `Settings` 单例加载并导出，业务模块只能从 `settings` 读取配置。
3. **版本控制安全**：仓库仅提交 `.env.example` 模板文件，**真实的 `.env` 必须写入 `.gitignore`**，防止泄露账号密码与密钥。
4. **标准 `.env.example` 参考清单**：

```dotenv
# ================= 应用基础配置 =================
APP_NAME=TOPCon工艺优化与EL缺陷检测系统
APP_ENV=dev
APP_HOST=0.0.0.0
APP_PORT=8000
APP_DEBUG=true
API_PREFIX=/api
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

# ================= 简版账号认证（默认 root 管理员）与 JWT =================
JWT_SECRET_KEY=replace-with-a-random-long-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
DEFAULT_ROOT_USERNAME=root
DEFAULT_ROOT_PASSWORD=change-me-in-local-env

# ================= PostgreSQL 业务主库（含 pgvector 扩展） =================
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_postgres_password
POSTGRES_DB=topcon_opt_el
POSTGRES_POOL_SIZE=10
POSTGRES_MAX_OVERFLOW=20

# ================= Redis 缓存与异步状态 =================
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
REDIS_CACHE_TTL_SECONDS=300

# ================= MinIO 对象存储 =================
MINIO_ENDPOINT=127.0.0.1:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_SECURE=false
MINIO_EL_BUCKET=el-images
MINIO_MODEL_BUCKET=models
MINIO_PRESIGNED_EXPIRE_SECONDS=900

# ================= 存储策略与写穿透缓存 =================
STORAGE_BACKEND=minio
# 可选 minio（默认推荐，保留对象存储与预签名 URL）或 local（本地调试免开 MinIO）
LOCAL_TEMP_DIR=./runtime_tmp
LOCAL_CACHE_DIR=./runtime_tmp/el_cache
LOCAL_CACHE_MAX_GB=10
TORCH_DEVICE=auto
# auto 表示有 GPU 自动选 cuda:0，无 GPU 自动回退 cpu；运行期不写死本地数据集路径

# ================= 大批次上传并发与效率 =================
UPLOAD_CHUNK_SIZE_MB=1
MAX_SINGLE_IMAGE_MB=10
MINIO_UPLOAD_CONCURRENCY=8
DB_BULK_INSERT_SIZE=500
YOLO_INFER_BATCH_SIZE=16
UPLOADING_BATCH_TTL_HOURS=24

# ================= 异步任务与计算并发限流 =================
ASYNC_MAX_WORKERS=2
MAX_UPLOAD_IMAGES_PER_BATCH=5000
DEFAULT_PAGE_SIZE=12
MAX_PAGE_SIZE=100
# 注意：.env 仅存放部署与基础设施参数，算法训练/微调超参禁止写入 .env（一律由训练页面通过接口动态传参并经 Pydantic 校验）

# ================= MCP Streamable HTTP 服务端（方案 A：自研合规实现） =================
MCP_ENABLED=true
MCP_ENDPOINT_PATH=/api/mcp
MCP_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
MCP_MAX_BODY_BYTES=12582912
MCP_MAX_IMAGE_BYTES=7340032
MCP_KEY_PREFIX=topcon_sk_
```

---

## 四、标准前后端分离目录结构（`back/`）

后端采用清晰的分层架构，与前端 `../front/` 完全解耦，通过 REST JSON 接口通信：

```text
back/
├── agent.md                      # 本规范文档（AI 与开发者必读）
├── .env                          # 本地真实环境变量（加入 .gitignore，不提交）
├── .env.example                  # 环境变量模板（随代码提交）
├── requirements.txt              # 锁定后的 Python 依赖清单
├── doc/                          # 项目知识库（只读参考，禁止随意覆盖）
│   └── 系统功能与实现方案详述（供导师审阅）.md
├── sql/                          # PostgreSQL 建表脚本（含 CREATE EXTENSION IF NOT EXISTS vector;）与初始化种子数据
│   └── init_schema.sql
├── app/
│   ├── main.py                   # FastAPI 入口：注册路由、CORS、全局异常处理、生命周期钩子
│   ├── core/                     # 基础设施层
│   │   ├── config.py             # Pydantic Settings 读取 .env
│   │   ├── database.py           # SQLAlchemy Engine / SessionLocal / get_db
│   │   ├── redis_client.py       # Redis 连接封装、缓存与任务进度/取消信号读写
│   │   ├── storage.py            # 存储抽象（支持 minio/local）、Write-Through 写穿透缓存、LRU 淘汰与按页签发预签名 URL
│   │   ├── security.py           # bcrypt 密码哈希与 JWT 签发/校验
│   │   ├── exceptions.py         # 统一业务异常定义与全局处理器
│   │   ├── response.py           # 统一响应信封与分页响应构造工具
│   │   ├── task_runner.py        # 双线程池隔离执行器（I/O 池 + GPU/计算池，同步写入 Redis 与 PostgreSQL async_tasks）
│   │   └── constants.py          # 17 维特征清单、5 维物理安全窗口、7 类 EL 缺陷字典
│   ├── models/                   # SQLAlchemy ORM 实体（对应 10 张 PostgreSQL 表）
│   ├── schemas/                  # Pydantic 请求/响应 DTO 与分页模型
│   ├── api/                      # 路由控制层（仅负责参数校验、调用 Service、包装响应）
│   │   └── v1/
│   │       ├── auth.py           # 登录、当前用户信息 & 管理员新增/分页管理用户
│   │       ├── dashboard.py      # 页面 1：核心数据看板
│   │       ├── batches.py        # 页面 2：.xlsx 上传建批、批数据 CRUD（分页）& 导出插补后 .xlsx
│   │       ├── optimization.py   # 页面 3：效率预测、SHAP 解释、IPSO 寻优 & 单维参数敏感度扫描（What-If）
│   │       ├── el_inspect.py     # 页面 4：EL 批量/单张补测、独立即时快检、缺陷空间热力图、人工复核 & 导出 YOLO .zip
│   │       ├── archive.py        # 页面 5：融合档案、Z-Score 排查、阈值配置 & 批次融合诊断报告导出
│   │       ├── models_mgr.py     # 页面 6：模型在线训练/迭代微调、历史模型 CRUD & 双模型并排对比
│   │       ├── tasks.py          # 页面 7：后台异步任务中心
│   │       ├── mcp_keys.py       # 人类 JWT 会话专属：MCP 令牌创建/列表/启停/吊销（防自生）
│   │       └── mcp.py            # 无状态 Streamable HTTP 单端点 /api/mcp：原生 JSON-RPC 2.0 路由、合规校验与 8 个工具分发
│   ├── services/                 # 业务逻辑编排层（事务控制、跨库联动、缓存刷新）
│   ├── ml/                       # 算法与模型封装层（隔离纯算法逻辑，不直接依赖 HTTP）
│   │   ├── efficiency/           # 智能插补、四模型交叉验证、SHAP、增量续训/合并重训、IPSO
│   │   └── el_yolo/              # RAW/CLAHE/SCI 预处理、SPD-Conv、MPDIoU、批量推理、难例筛选与两阶段抗遗忘微调封装
│   └── utils/                    # 通用工具（.xlsx 解析校验、Z-Score 计算、文件清理）
└── tests/                        # pytest 单元测试与接口联调测试
```

**分层职责红线**：
- **`api/` 层**：禁止编写 SQL、禁止直接调用 MinIO/PyTorch、禁止堆砌业务逻辑；
- **`services/` 层**：统一编排 PostgreSQL 事务、MinIO 对象操作、Redis 缓存更新及异步任务状态上报；
- **`ml/` 层**：保持输入输出为纯 `DataFrame / ndarray / dict / 文件路径`，方便脱离 Web 单独跑论文对比与消融实验。

---

## 五、核心业务规则与架构红线

1. **10 张 PostgreSQL 核心表（含 `pgvector` 扩展，严格对齐 `back/doc/` 并含极简 `mcp_api_keys`）**：
   - `users`、`sensor_thresholds`、`batches`、`batch_process_data`、`efficiency_predictions`、`optimization_tasks`、`el_inspection_records`、`model_registry`、`async_tasks`、`mcp_api_keys`。
   - `model_registry` 必须包含版本血缘字段：`parent_model_id`、`train_mode`（`from_scratch` / `finetune` / `merge_retrain`）、`train_batches_json`、`minio_weight_key`、`is_default`。
   - `async_tasks` 必须支持 `task_type`（`batch_fusion` / `model_train` / `ipso_opt`）、`status`（`PENDING` / `RUNNING` / `DONE` / `FAILED` / `CANCELED`）、`progress`、`current_stage`、`log_summary`。
   - `mcp_api_keys` 仅包含：`key_id`、`user_id`、`name`、`key_prefix`、`key_hash`（SHA-256，不存明文）、`scopes_json`、`status`（`active` / `disabled` / `revoked`）、`rate_limit_per_min`、`requests_used`、`expires_at`、`last_used_at`、`created_at`。
2. **输入校验红线（严禁手工逐项录入）**：
   - 工艺数据上传**只允许标准 `.xlsx` 文件**（通过文件扩展名与 `openpyxl` 表头严格校验），拒绝 `.csv` 或手工逐项录入接口；
   - 必须精确对齐 **17 维输入特征**（5 维连续数值：`CSI_T (μm)`、`CSI_R (Ω·cm)`、`IPL_T (nm)`、`DOP_T (nm)`、`AT (℃)`；12 维类别：`CT`、`PN`、`IBC`、`DS`、`CSI_O`、`CSI_G`、`IPL_M`、`IPL_P`、`DOP_D`、`DOP_M`、`DOP_A`、`HM`）以及可选目标列 `Eff (%)`。
3. **5 维物理安全窗口硬约束**：
   - `AT`：`800 ~ 930 ℃`；`IPL_T`：`1.2 ~ 1.9 nm`；`DOP_T`：`20 ~ 220 nm`；`CSI_T`：`150 ~ 210 μm`；`CSI_R`：`0.8 ~ 3.0 Ω·cm`。
   - IPSO 寻优每次迭代必须执行边界投影裁剪（`np.clip`），Z-Score 偏离度排查共用同一组窗口配置。
4. **全站分页与 MinIO 按页签发 URL 红线**：
   - 凡是列表与 EL 图像查询接口（看板最近批次、批次管理、EL 检测明细、融合档案图像、历史模型、异步任务），**必须接收 `page` 与 `page_size` 参数并执行后端分页**（禁止一次性全量返回）；
   - MinIO 预签名 URL **仅对当前页返回的记录（如 6~24 张）按需签发**，严禁对整批数千张图片批量签发。
5. **级联删除与默认模型保护**：
   - 删除批次时，必须执行**四端级联清理**：PostgreSQL 关联子表、`MinIO` 中 `el-images/{batch_id}/` 前缀下的全部对象、`Redis` 中对应缓存，以及本地写穿透缓存目录 `LOCAL_CACHE_DIR/{batch_id}/`；
   - `is_default=True` 的默认启用模型禁止直接删除，必须先切换其他模型为默认后再删。
6. **异步任务与模型迭代红线**：
   - 多源批次融合、在线模型训练、IPSO 寻优接口必须**立即返回 `task_id`**，不得阻塞 HTTP 线程；执行期间定期检查 Redis 取消标记；
   - 效率模型迭代更新（基于父模型 A + 新批次 2 → 模型 C）必须校验所选新批次包含有效实测 `Eff (%)` 标签，缺失标签的纯推理批次必须拦截并返回明确中文提示；
   - EL 模型迭代微调（基于父模型 `.pt` 权重 + 人工复核修正标注的新批次）须遵循第 5.4 节「低置信度难例挖掘与两阶段抗遗忘微调规范」，并将新权重独立归档，严禁覆盖父模型权重文件。
7. **范围禁区（严禁重新引入）**：
   - **禁止**引入 `RBAC` 多角色权限、`MQTT`、`OPC UA`、`InfluxDB`、`WebSocket` 长连接推流、`S-BFPN` 高风险颈部网络重构、`AAS` 及「大屏」模式。

### 5.1 写穿透本地缓存（Write-Through Cache）规范
1. **上传双写、训练零重复拉取**：批次 EL 图像上传时先落盘至 `LOCAL_CACHE_DIR/{batch_id}/raw/`，再经 I/O 池（`MINIO_UPLOAD_CONCURRENCY=8`）并发归档至同机/同内网 MinIO；严禁将 MinIO 部署在公网远程节点而训练跑在本地。
2. **读优先命中缓存、未命中回源**：推理与模型迭代训练组装数据集时，**优先命中 `LOCAL_CACHE_DIR/{batch_id}/raw/`**（0 重复拉取、0 额外网络带宽），仅当换机或缓存被淘汰未命中时，才经 I/O 池从 MinIO 并发回源一次并重新写入本地缓存。
3. **LRU 容量淘汰与活跃锁保护**：本地缓存总占用超过 `LOCAL_CACHE_MAX_GB` 时，按最近最少使用（LRU）顺序淘汰非活跃批次目录；**严禁淘汰正在执行融合、检测或训练任务锁定的批次**。
4. **可切换存储抽象**：所有对象读写统一经由 `app/core/storage.py`，通过 `.env` 的 `STORAGE_BACKEND=minio|local` 切换；默认 `minio` 保留完整对象存储与预签名 URL 能力，调试期可一键切换 `local` 免开 `minio.exe`。

### 5.2 大批次数据上传并发与效率规范（1,000~5,000 张 EL 图）
1. **两段式分片并发上传（兼顾 `.zip` 打包通道）**：
   - `POST /api/v1/batches/init`：校验标准 `.xlsx` 工艺表，生成唯一 `batch_id` 并写入状态为 `UPLOADING` 的批次主记录；
   - `POST /api/v1/batches/{batch_id}/images/chunk`：前端按每片 `20~50` 张切分、以 `4~6` 路并发上传，单个分片失败可独立重试，无需重传整批；同时提供可选 `.zip` 压缩包上传通道（后端流式安全解压，校验路径防穿越）；
   - `POST /api/v1/batches/{batch_id}/commit`：确认文件数量与完整性，立即投递后台融合任务并返回 `task_id`（目标 HTTP 响应 `< 200 ms`）。
2. **流式写盘防 OOM**：读取 `UploadFile` 时必须按 `UPLOAD_CHUNK_SIZE_MB`（默认 `1 MB`）分块流式写入本地缓存并校验扩展名、文件头魔数与单张上限（`MAX_SINGLE_IMAGE_MB`），**严禁把整批图片一次性读入内存**。
3. **MinIO 并发归档 + PostgreSQL 批量写入**：I/O 池调用 `fput_object` 以 `MINIO_UPLOAD_CONCURRENCY`（默认 `8`）路并发上传至 MinIO；数据库入库必须使用 SQLAlchemy `bulk_insert_mappings` 或批量 `INSERT`（每 `DB_BULK_INSERT_SIZE=500` 条一批），**严禁在 `for` 循环中逐条 `commit`**。
4. **YOLOv8 Batch 批量推理**：后台融合任务调用 YOLOv8 推理时必须按 `YOLO_INFER_BATCH_SIZE`（默认 `16`，显存允许时可调 `32`）批量送入 GPU，替代逐张串行调用。
5. **孤儿批次自动清理**：对超过 `UPLOADING_BATCH_TTL_HOURS`（默认 `24` 小时）仍未执行 `commit` 的 `UPLOADING` 异常中断批次，由后台清理任务按四端规则释放本地缓存、对象碎片与占位记录。

### 5.3 简版账号体系与默认 `root` 管理员规范
1. **启动幂等初始化 `root`**：FastAPI `lifespan` 启动时检查 `users` 表；若 `DEFAULT_ROOT_USERNAME`（默认 `root`）不存在，则使用 `bcrypt` 哈希 `DEFAULT_ROOT_PASSWORD` 自动写入并标记 `is_admin=True`；若已存在则不覆盖密码，避免重启重置已修改的口令。
2. **轻量表结构（不做多角色 RBAC）**：`users` 表仅维护 `id`、`username`、`password_hash`、`display_name`、`is_admin`、`is_active`、`created_at` 字段，**严禁扩展角色表、权限表或菜单授权表**。
3. **管理员新增用户与保护规则**：通过 `Depends(require_admin)` 限制用户新增、启停与分页列表接口仅 `is_admin=True` 管理员（如 `root`）可调用；`root` 账户受保护，禁止被删除、停用或降权；所有已登录用户均正常访问全部 7 个核心业务页面。

### 5.4 EL 模型低置信度难例挖掘与两阶段抗遗忘微调规范
> **参数设计原则**：所有算法与微调超参**严禁写死在 `.env` 或代码中**，一律由前端训练/复核页面动态传入，后端通过 Pydantic Schema 提供推荐默认值与安全范围校验，并将每次实际使用的超参完整落库至 `model_registry` 与 `async_tasks` 以便追溯与复现。

1. **低置信度难例筛选（联动页面 4 人工复核，查询参数动态可调）**：`el_inspection_records` 分页查询接口支持 `only_uncertain: bool = False`、`conf_min: float = 0.25`、`conf_max: float = 0.55`（Schema 校验 `0.0 <= conf_min < conf_max <= 1.0`），优先筛出模型最拿不准的待复核图像推送给质检员；人工确认或修正框类别后标记 `is_reviewed=True`，作为后续高价值微调样本集。
2. **经验回放混采与动态超参（联动页面 6 训练表单，Pydantic Schema 校验）**：
   - `enable_two_stage: bool = True`（支持前端切换“两阶段冻结微调”与“直接全网微调”，便于论文做对照实验）
   - `stage1_freeze_layers: int = 10`（允许范围 `0 ~ 20`）
   - `stage1_epochs: int = 10`（允许范围 `1 ~ 100`）
   - `stage1_lr0: float = 0.005`（允许范围 `1e-5 ~ 0.1`）
   - `stage2_epochs: int = 20`（允许范围 `1 ~ 200`）
   - `stage2_lr0: float = 0.002`（允许范围 `1e-5 ~ 0.05`）
   - `replay_ratio: float = 0.3`（允许范围 `0.0 ~ 1.0`，设为 `0` 即关闭经验回放；不为 `0` 时从父模型历史批次分层抽样旧样本混入训练清单，优先命中 `LOCAL_CACHE_DIR` 写穿透缓存，0 重复拉取）
3. **两阶段冻结微调流程（父模型 A → 子模型 C）**：
   - **阶段一（冻结骨干适应新分布）**：当 `enable_two_stage=True` 时，加载父模型 `.pt` 权重，冻结骨干网络前 `stage1_freeze_layers` 层，按 `stage1_epochs`、`stage1_lr0` 仅微调检测头（Neck/Head）；
   - **阶段二（解冻低学习率联合精调）**：加载阶段一最佳权重（若关闭两阶段则直接加载父模型 `.pt` 权重），解冻全网（`freeze=0`），按 `stage2_epochs`、`stage2_lr0` 联合精调；
   - **权重归档与超参留痕**：新权重独立上传至 MinIO `models/el/{version}.pt`，严禁覆盖父模型权重；并在 `model_registry` 中记录 `replay_batches`、本次提交的完整两阶段超参配置以及新/旧测试集对比评估指标（支撑论文“新批次提升幅度 vs 旧测试集掉点幅度”验证）。

### 5.5 轻量高频业务接口规范（单张快检、报告导出与版本对比）
> **原则**：以下 3 项增强接口均为无新页面、无新数据库表的轻量能力，直接复用现有 `model_registry` 与存储抽象。

1. **单张 EL 图像独立即时快检（不绑批次）**：
   - 接口：`POST /api/v1/el/detect-single`（`multipart/form-data`：`file`、`model_id`、`enable_sci: bool = True`、`conf_thres: float = 0.25`）。
   - 行为：同步校验图片并执行单图推理，直接返回标注图预览（Base64 或临时流）、缺陷框列表（类别、置信度、归一化坐标、是否低置信难例）及推理耗时（ms）；**默认不写入 `batches` / `el_inspection_records` 与 MinIO 批次目录**，避免污染正式批次台账。仅当用户主动点击「归档到指定批次」时，才复用追加接口落库。
2. **单批次融合诊断报告导出**：
   - 接口：`GET /api/v1/archive/batches/{batch_id}/report?format=html|pdf`。
   - 行为：聚合该批次 17 维特征、效率预测（`Eff / Voc / Jsc / FF`）与 SHAP 正负向贡献、EL 良率与 7 类缺陷分布统计，以及 Z-Score 标准化偏离度排查排序，生成结构化可下载/打印的质检诊断报告（默认支持 HTML 自包含模板导出与浏览器另存 PDF）。
3. **历史模型双版本并排对比**：
   - 接口：`GET /api/v1/models/compare?model_a={id1}&model_b={id2}`。
   - 行为：校验两个模型存在且 `model_type` 一致（均为 `eff_reg` 或均为 `el_det`），直接从 `model_registry` 计算并返回指标差值（`ΔRMSE / ΔMAE / ΔR²` 或 `ΔmAP@0.5 / Δstar_crack / ΔFPS`）、版本血缘差异、训练批次差异与超参配置对比。
4. **工艺参数单维敏感度扫描（What-If 鲁棒性曲线）**：
   - 接口：`POST /api/v1/optimization/sensitivity`（入参：`params_17d`、`target_feature`、`model_id`、`steps: int = 25`）。
   - 行为：固定其他 16 维特征，对指定 1 维连续特征在安全窗口内均分 25 点评估预测效率曲线（目标耗时 `< 50 ms`），返回点集、窗口峰值及鲁棒高效平台区间（距离峰值 `0.05%` 以内的参数宽容范围）。
5. **电池片 EL 缺陷空间热力图**：
   - 接口：`GET /api/v1/el/batches/{batch_id}/heatmap?cls_id=...`。
   - 行为：聚合当前批次有效缺陷框中心坐标 `(xc, yc)`，返回空间热力点及四象限集中度提示（某象限占比 `≥ 45%` 时提示疑似机械手/传送带局部磕碰，否则提示分布均匀建议优先排查前道热工艺）。
6. **数据资产一键导出（插补后 `.xlsx` & 标准 YOLO `.zip`）**：
   - `GET /api/v1/batches/{batch_id}/export-imputed-xlsx`：导出经 `KNNImputer` 插补后的标准 17 维 `.xlsx` 工艺表（含可选 `Eff (%)` 列）；
   - `GET /api/v1/el/batches/{batch_id}/export-yolo-zip?only_reviewed=true`：打包标准 YOLO 数据集（`images/` + `labels/*.txt` + `data.yaml`），便于无缝传输至云端高配 GPU 复现训练。

### 5.6 MCP Streamable HTTP 服务端与令牌管理规范（方案 A：自研合规实现）
> **架构定位**：参考 `short_links` 无状态单端点模式，用 FastAPI 原生实现轻量化 `app/api/v1/mcp.py`，零第三方 MCP SDK 升级冲突，并补齐最新官方 Streamable HTTP 协议的 4 项合规校验；**只做工具暴露，不自建聊天界面或 Agent 编排**。

1. **最新官方 MCP Streamable HTTP 4 项合规要求**：
   - **单一无状态端点 + `GET` / `Accept` 处理**：`POST /api/mcp` 处理 JSON-RPC 2.0 标准方法（`initialize`、`notifications/initialized` 返回 `202 Accepted`、`ping`、`tools/list`、`tools/call`）；无状态服务端对 `GET /api/mcp` 显式返回 `405 Method Not Allowed`；校验请求头 `Accept` 支持 `application/json`（及可选 `text/event-stream`）。
   - **协议版本白名单协商与请求头校验**：服务端维护支持的协议版本白名单（如 `["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]`），`initialize` 仅协商白名单内版本；后续请求校验 `MCP-Protocol-Version` Header（如请求体 `_meta` 同时声明协议版本则须保持一致，不匹配或不支持时返回 `400 Bad Request` 与对应 JSON-RPC 错误码）。
   - **`Origin` 防 DNS 重绑定校验**：若请求携带 `Origin` 头且不在 `.env` 的 `MCP_ALLOWED_ORIGINS` 白名单内，一律返回 `403 Forbidden`（无 `Origin` 头的非浏览器 Agent / CLI 客户端正常放行）。
   - **结构化工具契约**：每个工具声明完整 `inputSchema` 与 `outputSchema`；执行成功时同时返回可读文本 `content` 与机器可读 `structuredContent`，参数或业务错误标记 `isError: true`。
2. **极简 `mcp_api_keys` 令牌安全规范**：
   - 生成 `MCP_KEY_PREFIX`（默认 `topcon_sk_`）开头的高熵随机令牌，**明文 `secret_key` 仅在创建成功当次返回一次**，数据库仅存储脱敏前缀 `key_prefix` 与 SHA-256 `key_hash`。
   - **防自生红线**：`/api/v1/mcp-keys/*` 令牌创建/列表/启停/吊销接口**仅允许人类 Web 登录 JWT 会话访问**，严禁持 `topcon_sk_*` 机器令牌创建、修改或吊销其他令牌。
   - **每次调用校验与限流**：`/api/mcp` 鉴权时校验 `status == 'active'`、未过 `expires_at`、`scopes_json` 覆盖目标工具、Redis 分钟级限流（`rate_limit_per_min`），并异步累加 `requests_used` 与更新 `last_used_at`；单次请求体上限 `MCP_MAX_BODY_BYTES`（默认 `12 MiB`），单图 Base64 解码上限 `MCP_MAX_IMAGE_BYTES`（默认 `7 MiB`）。
3. **精选 8 个安全可控的 MCP Tools（全部复用 `app/services/`，严禁暴露删除与用户管理接口）**：
   - `get_dashboard_summary`（`dashboard.read`）：获取全局看板核心统计指标
   - `list_batches`（`batches.read`）：按页/按状态查询历史融合批次
   - `get_batch_diagnosis`（`batches.read`）：按 `batch_id` 获取融合档案与 Z-Score 偏离度排查排序
   - `predict_efficiency_and_shap`（`efficiency.predict`）：传入 17 维特征或 `batch_id`（可选 `model_id`）返回预测效率与 SHAP 贡献
   - `run_ipso_optimization`（`efficiency.optimize`）：在 5 维物理安全窗口硬约束下启动 IPSO 寻优
   - `detect_single_el_image`（`el.detect`）：传入单张 EL 图 Base64（≤ `7 MiB`）+ 模型/SCI/阈值，同步返回检测框与耗时（默认不入库）
   - `list_or_compare_models`（`models.read`）：查询历史模型版本/血缘，或并排对比 2 个同类型模型
   - `get_async_task_status`（`tasks.read`）：按 `task_id` 查询后台异步任务进度与阶段日志

---

## 六、强制中文注释与代码风格规范（核心红线）

为了方便人类程序员快速阅读、维护和答辩讲解源码，本仓库内**所有 `.py` 文件必须严格遵守以下注释规范**：

1. **全中文注释**：文档字符串（Docstring）、步骤注释、常量含义说明以及接口返回给前端的业务错误提示，一律使用清晰、自然的中文编写（技术专有名词如 `PostgreSQL`、`MinIO`、`Redis`、`YOLOv8`、`batch_id` 可保留英文）。
2. **每个函数前必须编写完整的中文函数说明（Docstring）**，至少包含以下三要素（有异常时补第四要素）：
   - **功能说明**：一句话讲清楚函数做什么；
   - **入参**：逐个列出参数名、类型、含义及默认值说明；
   - **出参**：说明返回值类型及具体字段含义；
   - **异常说明**（如主动抛出异常）：说明触发条件与异常类型。
3. **函数体内部必须采用编号步骤注释**：按执行顺序使用 `# 1. xxx`、`# 2. xxx`、`# 3. xxx` 清晰拆解每个逻辑环节，严禁编写没有步骤注释的长段代码。
4. **类型注解与统一响应格式**：
   - 所有函数签名必须标明完整的 Python Type Hints；
   - 所有业务 API 统一返回 `{ "code": 200, "message": "操作成功", "data": ... }`；
   - 所有分页接口 `data` 统一结构为 `{ "items": [...], "total": 100, "page": 1, "page_size": 12 }`。

### 6.1 标准函数编写范例（所有新建代码须参照此格式）

```python
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.core.exceptions import BusinessException
from app.models.batch import Batch
from app.models.model_registry import ModelRegistry


def validate_and_create_iterative_eff_task(
    db: Session,
    parent_model_id: str,
    batch_ids: List[str],
    train_mode: str,
    version_tag: str,
    remark: Optional[str] = None,
) -> Dict[str, str]:
    """
    功能说明：校验效率预测模型迭代训练所需的父模型与新批次标签完整性，并创建异步训练任务记录。
    入参：
        db (Session): SQLAlchemy 数据库会话对象，用于查询模型与批次信息并写入任务记录。
        parent_model_id (str): 作为迭代起点的父模型唯一标识（模型 A）。
        batch_ids (List[str]): 本次用于增量更新或合并重训的批次编号列表（如新批次 2）。
        train_mode (str): 训练模式，仅允许 "finetune"（增量续训）或 "merge_retrain"（合并历史数据重训）。
        version_tag (str): 新生成子模型 C 的版本标签（如 "eff_xgb_knn_v2.2"）。
        remark (Optional[str]): 可选的模型备注说明，默认为空。
    出参：
        Dict[str, str]: 包含异步任务与目标版本信息的字典，字段为：
            - task_id: 已投递后台异步任务的唯一编号；
            - status: 初始任务状态（固定为 "PENDING"）；
            - target_version: 本次计划产出的新模型版本标签。
    异常说明：
        BusinessException: 当父模型不存在、训练模式非法、未选择批次或所选批次缺少实测 Eff(%) 标签时抛出。
    """
    # 1. 校验训练模式是否合法，防止传入不支持的策略名称
    allowed_modes = {"finetune", "merge_retrain"}
    if train_mode not in allowed_modes:
        raise BusinessException(f"不支持的迭代训练模式：{train_mode}，仅允许 finetune 或 merge_retrain")

    # 2. 校验至少选择一个增量批次，并去除重复批次号
    unique_batch_ids = list(dict.fromkeys(batch_ids))
    if not unique_batch_ids:
        raise BusinessException("请至少选择一个包含实测 Eff(%) 标签的新批次用于迭代训练")

    # 3. 查询父模型 A 是否存在且任务类型为效率预测（eff_reg）
    parent_model = (
        db.query(ModelRegistry)
        .filter(ModelRegistry.model_id == parent_model_id, ModelRegistry.model_type == "eff_reg")
        .first()
    )
    if parent_model is None:
        raise BusinessException(f"未找到指定的父效率预测模型：{parent_model_id}")

    # 4. 逐批检查是否具备有效的实测 Eff(%) 标签，拦截纯推理无标签批次
    batches = db.query(Batch).filter(Batch.batch_id.in_(unique_batch_ids)).all()
    found_ids = {item.batch_id for item in batches}
    missing_ids = [bid for bid in unique_batch_ids if bid not in found_ids]
    if missing_ids:
        raise BusinessException(f"以下批次不存在：{', '.join(missing_ids)}")

    unlabeled_ids = [item.batch_id for item in batches if not item.has_eff_label]
    if unlabeled_ids:
        raise BusinessException(
            f"批次 {', '.join(unlabeled_ids)} 缺少实测 Eff(%) 标签，无法用于效率模型迭代训练"
        )

    # 5. 创建异步任务记录并写入数据库（实际训练逻辑由后台线程池执行）
    task_id = _create_model_train_task_record(
        db=db,
        parent_model_id=parent_model_id,
        batch_ids=unique_batch_ids,
        train_mode=train_mode,
        version_tag=version_tag,
        remark=remark,
    )

    # 6. 返回任务标识供前端跳转后台异步任务中心轮询进度
    return {
        "task_id": task_id,
        "status": "PENDING",
        "target_version": version_tag,
    }
```

---

## 七、AI Agent 与开发者协作工作流

1. **动手前先读规范**：先查阅本文件 `agent.md` 与 `doc/系统功能与实现方案详述（供导师审阅）.md`，确认当前任务属于哪一个页面/接口/表结构。
2. **先定义契约，再写实现**：新增接口时按 `sql/ → models/ → schemas/ → services/ → api/v1/ → tests/` 的顺序推进，避免各层字段名不一致。
3. **写完必做自检**：
   - 检查是否遗漏中文函数说明（功能说明 / 入参 / 出参）或函数体编号步骤注释（`# 1.`、`# 2.`……）；
   - 检查是否出现硬编码密码/路径/桶名或写死的本地数据集路径（必须走 `settings` 与动态批次数据）；
   - 检查大批次上传是否采用两段式分片/流式写盘、`fput_object` 并发归档与 `bulk_insert_mappings` 批量入库（严禁整批读内存或逐条 `commit`）；
   - 检查是否实现 Write-Through 写穿透缓存命中（训练/推理零重复拉取）、LRU 淘汰活跃锁保护与四端级联清理；
   - 检查查询接口是否实现分页、EL 图片是否按页签发预签名 URL、耗时流程是否异步化；
   - 运行 `pytest` 或最小烟雾测试验证变更后无语法错误与导入报错。
4. **文件保护边界**：严禁修改 `../material/` 下的任何原始数据集文件；严禁未经确认覆盖 `doc/` 目录中的方案文档。
5. **变更可追溯**：每完成一个阶段模块后，同步更新 `.env.example`（如有新增配置项）、`sql/init_schema.sql`（如有表结构变化）与 `requirements.txt`（如有新增依赖）。
