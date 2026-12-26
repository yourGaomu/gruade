# 多源异构数据融合驱动的TOPCon量产全链条AI优化平台 — 项目落地开发指南（第一阶段MVP与三阶段规划）

> **文档用途**：本文件是一份自包含的工程交接规范。**任何接手开发的模型或工程师**，即使没有任何前置对话上下文，也可以仅依据本文件直接落地**第一阶段（Phase 1）可运行的 Web 全栈 MVP 系统**，并确保与已审核通过的本科毕业论文开题报告（`2301061121-张智超-开题报告.docx`）保持严格一致，方便后续论文第 3~6 章撰写、截图与答辩演示。

---

## 一、项目速览与直接启动指令

### 1.1 基本信息与工作区边界

| 项目 | 内容 |
| :--- | :--- |
| **课题名称** | 多源异构数据融合驱动的TOPCon量产全链条AI优化平台设计与实现 |
| **学院与专业** | 成都工业学院 · 人工智能学院 · 物联网工程 |
| **学生姓名 / 学号** | 张智超 / `2301061121` |
| **架构定位** | 物联网工程 `端侧多协议采集 → 边缘对齐与分库存储 → AI算法服务 → Web业务应用` |
| **代码存放目录** | **必须新建并使用 `c:\Users\mcymn\Desktop\gradu\topcon-platform\`**（含 `backend/` 与 `frontend/`） |
| **受保护的现有文件** | 根目录下的所有 `.docx`、`.pptx`、`paper/`、`开题报告_*.md`、`开题答辩汇报精简版.md` 及图片均为毕业文档与参考文献资产，**严禁修改、移动或删除** |

> **一致性硬要求**：开题报告与后续毕业论文第 4~6 章已明确承诺 **FastAPI + Vue 3 + Element Plus + ECharts** 技术栈、**InfluxDB + MySQL + Redis** 三库映射设计、**XGBoost / RF / MLP + SHAP + 约束 IPSO**、**改进 YOLOv8（SCI/SPD/S-BFPN/MPDIoU）** 以及**六大核心 Web 功能模块**。第一阶段虽然使用高仿真 Mock 数据实现零依赖启动，但路由、字段名、参数范围、图表类型、模块编号和仓储抽象层必须与最终方案 **1:1 对齐**。

### 1.2 可直接复制给外部开发模型的启动 Prompt

将以下内容与本文档一并发给任意编程模型/Agent 即可直接启动第一阶段开发：

```text
请你严格按照《项目落地开发指南_第一阶段MVP与三阶段规划.md》中的规范，在 `c:\Users\mcymn\Desktop\gradu\topcon-platform\` 目录下完整实现本项目的【第一阶段（Phase 1）核心功能 MVP】。

要求：
1. 绝对不要修改、移动或删除 `c:\Users\mcymn\Desktop\gradu\` 根目录下的任何已有 `.docx`、`.pptx`、`paper/` 或 `.md` 文件。
2. 后端使用 Python FastAPI（+ Pydantic v2 + NumPy + Pillow），前端使用 Vue 3（Vite + Composition API + Pinia + Vue Router 4 + Element Plus + ECharts 5 + Axios）。
3. 第一阶段必须实现零外部数据库/GPU 依赖的本地启动：内置仓储抽象层（Mock 内存/JSON 持久化实现，保留第二阶段切换 MySQL/InfluxDB/Redis 的接口）、机理一致的 TOPCon 效率预测代理计算、实时运行的约束 IPSO/PSO NumPy 迭代寻优、以及使用 Pillow 程序化生成的 640×640 拟真太阳能电池片 EL 灰度样本图（含主栅、细栅与真实位置标注缺陷）。
4. 完整实现文档第六节定义的全部【六大核心功能模块】及对应 RESTful API，并以 `batch_id` 打通模块之间的跳转与联动。
5. UI 采用清爽规范的工业 B/S 风格（主色 `#0F2942` / `#1E6FA8`，背景 `#F5F7FA`，白色卡片，坐标轴与输入框标注清晰单位），避免花哨的霓虹暗黑科幻风。
6. 完成后请给出清晰的本地前后端启动命令，并逐项自检文档第七节的验收清单，确保前后端联调无报错、无 404、无跨域问题。
```

---

## 二、三阶段渐进落地路线图

为控制风险并确保每个阶段都具备可演示的产出，项目整体拆分为三个阶段推进：

### 第一阶段（Phase 1 — 当前目标）：核心功能全链路 MVP + 高仿真机理 Mock 数据
- **目标**：不依赖 Docker、外部数据库或 GPU 训练环境，**开箱即跑**，完整交付六大 Web 功能模块、全部 RESTful API 契约、真实的交互闭环与贴近TOPCon物理规律的高仿真数据。
- **核心交付**：
  1. 完整的 `backend/`（FastAPI）与 `frontend/`（Vue 3 + Element Plus + ECharts）工程骨架；
  2. 仓储与算法服务抽象层（`TimeSeriesRepository`、`RelationalRepository`、`CacheRepository`、`EfficiencyPredictorService`、`IpsoOptimizerService`、`ElInspectorService`）；
  3. 机理一致的 Mock 数据引擎（7 个工序工位、12 个预置批次含 3 个典型异常批次、秒级时序波形生成、17+5 维工艺特征、SHAP 正负贡献分解、真实 NumPy IPSO/PSO 迭代曲线）；
  4. `Pillow` 程序化生成的拟真 TOPCon 电池片 EL 灰度图库（含 `隐裂`、`断栅`、`黑斑`、`虚焊`、`正常` 五类样本及对应边界框真值），支持上传自定义图片体验检测与人工复核流程；
  5. 一键启动脚本与 `README.md` 运行说明。

### 第二阶段（Phase 2）：多协议边缘仿真、三库混合存储与真实 AI 模型接入
- **目标**：在不改动前端 Vue 页面与 REST API 契约的前提下，将 Phase 1 的 `Mock*` 实现替换为真实数据库、协议采集流与训练好的 AI 模型。
- **核心内容**：
  1. 通过 Docker Compose 部署 **InfluxDB 2.x**（高频设备时序）、**MySQL 8.0**（用户、配置、MES 配方、批次摘要、预测/寻优记录、EL 质检台账）、**Redis 7.x**（活跃批次状态缓存、实时告警计数、异步任务进度）；
  2. 编写基于 `paho-mqtt` 与 `asyncua`（OPC UA）的多工位、多速率数据流发生器，封装轻量化资产管理壳（AAS）JSON 子模型；实现滑动时间窗聚合（均值/极差/标准差）与 `3σ / IQR` 异常值清洗入库；
  3. 拉取 Zhou 等（*Advanced Materials*, 2024，`https://github.com/zhou4256/TOPCon`）开源的 **405 组真实 TOPCon 器件数据集**，完成 `Linear / RF / PyTorch MLP / XGBoost` 对比训练、真实 `SHAP` TreeExplainer 计算，并在量产工艺窗口约束下接入异步 `XGBoost-IPSO` 寻优服务；
  4. 基于公开太阳能电池片 EL 缺陷数据集（如 ELPV 及光伏扩展标注集，7:2:1 划分）训练并部署 **改进 YOLOv8**（引入 SCI 低照度增强、SPD 下采样、S-BFPN 融合结构与 MPDIoU 损失函数）。

### 第三阶段（Phase 3）：权限加固、实验脚本与并发压测验收
- **目标**：补齐工程安全性、完善毕业论文第 6 章所需的全部量化实验与系统测试数据。
- **核心内容**：
  1. 完善三类角色的 JWT + RBAC 后端路由鉴权与操作审计日志；
  2. 增强 Excel/CSV 批量导入校验与可打印版批次溯源报告（PDF/HTML 打印视图）；
  3. 编写可复现实验脚本：4 模型预测误差对照（`RMSE / MAE / R²`）、`PSO vs IPSO` 收敛代数对比、`YOLOv8` 消融实验（`Precision / Recall / mAP@0.5 / FPS`）；
  4. 使用 `Locust` 完成多接口并发压测，以及“单库直查 vs InfluxDB+MySQL+Redis 混合存储按批次摘要查询”耗时对比测试；
  5. UI 细节打磨、答辩演示脚本固化与离线环境备份。

---

## 三、第一阶段工程目录结构与技术栈规范

### 3.1 推荐目录结构

```text
c:\Users\mcymn\Desktop\gradu\topcon-platform\
├── README.md                          # 安装、启动、测试账号与接口说明
├── start_backend.ps1                  # Windows PowerShell 后端一键启动脚本
├── start_frontend.ps1                 # Windows PowerShell 前端一键启动脚本
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── main.py                    # FastAPI 入口、CORS、生命周期与路由挂载
│       ├── core/
│       │   ├── config.py              # 环境变量配置（Phase 2 可通过 STORAGE_MODE=db 切换）
│       │   ├── deps.py                # 依赖注入（绑定当前 Repository 与 Service 实现）
│       │   └── security.py            # 密码哈希与简易 JWT/Token 工具
│       ├── models/
│       │   └── schemas.py             # Pydantic v2 请求/响应模型与领域枚举
│       ├── repositories/
│       │   ├── interfaces.py          # 抽象基类（TimeSeries / Relational / Cache）
│       │   └── mock_repo.py           # Phase 1 内存 + JSON 文件持久化实现
│       ├── services/
│       │   ├── auth_service.py        # 用户认证、角色切换与权限校验
│       │   ├── config_service.py      # 工序站点、传感器测点与告警阈值管理
│       │   ├── monitor_service.py     # 模拟采集状态、AAS 载荷、时序波形、告警与批次台账
│       │   ├── predict_service.py     # 效率预测代理计算、SHAP 分解、四模型对比指标
│       │   ├── optimize_service.py    # 实时 NumPy 约束 IPSO/PSO 寻优与异步任务状态
│       │   ├── el_service.py          # EL 样本检测、上传图像分析、SCI 增强对比与人工复核
│       │   └── trace_service.py       # 批次全链条串联、正常窗口比对与异常工序提示
│       ├── mock/
│       │   ├── seed_data.py           # 预置用户、7 个工位、阈值规则、12 个批次（含3异常）
│       │   ├── physics_model.py       # TOPCon 机理一致代理方程与特征 SHAP 贡献计算
│       │   ├── el_generator.py        # Pillow 程序化生成 640×640 拟真 EL 样本图与缺陷真值
│       │   ├── state/                 # JSON 运行时持久化目录（自动生成，gitignore）
│       │   └── el_samples/            # 启动时自动生成的内置 EL 样本 PNG 图片
│       └── api/
│           └── v1/
│               ├── router.py          # 汇总挂载 /api/v1 子路由
│               ├── auth.py            # /api/v1/auth/*
│               ├── config.py          # /api/v1/config/*
│               ├── monitor.py         # /api/v1/monitor/* & /api/v1/batches/*
│               ├── predict.py         # /api/v1/predict/*
│               ├── optimize.py        # /api/v1/optimize/*
│               ├── el_inspect.py      # /api/v1/el/*
│               └── trace.py           # /api/v1/trace/*
└── frontend/
    ├── package.json
    ├── vite.config.js                 # 配置 /api 代理到 http://127.0.0.1:8000
    ├── index.html
    └── src/
        ├── main.js
        ├── App.vue
        ├── api/
        │   ├── http.js                # Axios 实例、Token 注入与统一错误处理
        │   └── index.js               # 各模块 API 封装
        ├── stores/
        │   ├── auth.js                # 当前用户、角色与演示角色快速切换
        │   └── app.js                 # 活跃告警数、全局选中的 batch_id、采集状态
        ├── router/
        │   └── index.js               # 路由与登录/菜单权限配置
        ├── layouts/
        │   └── MainLayout.vue         # 左侧可折叠导航栏 + 顶部状态栏 + 主内容区
        ├── components/
        │   ├── EChartBox.vue          # 响应式 ECharts 封装（监听 resize 与销毁）
        │   ├── KpiCard.vue            # 简洁数据指标卡片
        │   └── ElCanvasViewer.vue     # HTML5 Canvas EL 图像与缺陷框交互标注器
        └── views/
            ├── LoginView.vue          # 登录页（支持三类角色一键填充体验）
            ├── MonitorView.vue        # 模块 02：数据接入与产线实时监控（默认首页）
            ├── PredictView.vue        # 模块 03：转换效率预测与特征解释
            ├── OptimizeView.vue       # 模块 04：工艺参数寻优与配方推荐
            ├── ElInspectView.vue      # 模块 05：EL 图像在线质检与统计
            ├── TraceView.vue          # 模块 06：批次全链条溯源与联动分析
            └── ConfigView.vue         # 模块 01：用户权限与基础配置
```

### 3.2 技术栈与版本建议

- **后端（`backend/requirements.txt`）**：
  - `fastapi>=0.110,<1.0`
  - `uvicorn[standard]>=0.27`
  - `pydantic>=2.6,<3.0`
  - `numpy>=1.26`
  - `pillow>=10.2`
  - `python-multipart>=0.0.9`（支持 EL 图像与 CSV 文件上传）
  - `PyJWT>=2.8`（或标准库 HMAC 签发简易 Token）
- **前端（`frontend/package.json`）**：
  - `vue@^3.4.0`
  - `vite@^5.2.0`
  - `vue-router@^4.3.0`
  - `pinia@^2.1.7`
  - `element-plus@^2.7.0`
  - `@element-plus/icons-vue@^2.3.1`
  - `echarts@^5.5.0`
  - `axios@^1.7.0`

### 3.3 UI 视觉与交互规范

- **整体风格**：清爽、耐看的现代工业 B/S 管理系统风格（对齐开题答辩 PPT 配色），**严禁使用霓虹紫/赛博朋克暗黑风格**，文案中避免空洞热词（不要出现“底座”、“双引擎”、“赋能”、“态势大屏”、“抓手”等词）。
- **配色方案**：
  - 侧边栏与主标题深蓝：`#0F2942`
  - 主强调色/操作按钮工业蓝：`#1E6FA8`
  - 页面背景浅灰：`#F5F7FA`
  - 卡片底色：`#FFFFFF`，边框 `#E4E7ED`，圆角 `8px`
  - 语义状态色：正常/达标 `#16A34A`、预警 `#D97706`、超限/异常 `#DC2626`、信息 `#2563EB`
- **布局结构**：
  - 左侧固定可折叠菜单栏（显示 `01~06` 六大模块图标与名称，按角色控制配置页管理按钮权限）；
  - 顶部状态栏（高度 `56px`）：当前模块面包屑、模拟采集状态指示灯（`MQTT 在线` / `OPC UA 在线`）、未处理告警徽标（点击跳转告警列表）、全局批次快速搜索跳转框（直达模块 06 溯源页）、当前登录用户与快速角色切换下拉。
  - 所有 ECharts 图表坐标轴、表格列名与表单项必须标注清晰**物理单位**（如 `℃`、`s`、`W`、`nm`、`Ω/sq`、`Ω·cm`、`mV`、`mA/cm²`、`%`）。

---

## 四、TOPCon 领域机理、特征字典与高仿真 Mock 数据规范

> **关键提示**：光伏 TOPCon 电池有明确的文献工艺窗口，外部开发模型**不得随意编造违背物理常识的数值**（例如把退火温度写成 300℃，或把转换效率写成 38%）。请严格按本节参数生成数据与校验规则。

### 4.1 七个核心工序工位与传感器告警窗口

| 工位编码 | 工位名称 | 模拟协议 | 采样频率 | 关键传感器测点与单位 | 文献正常窗口 | 默认告警下限 / 上限 |
| :---: | :--- | :---: | :---: | :--- | :---: | :---: |
| `ST-01` | 制绒清洗 | `MQTT` | `1.0 Hz` | 槽液温度 `texture_temp` (`℃`)、碱液浓度 `koh_conc` (`%`) | `78~82 ℃` / `2.2~2.8 %` | `76~84 ℃` / `2.0~3.0 %` |
| `ST-02` | 硼扩散 | `OPC UA` | `0.5 Hz` | 扩散温区 `boron_temp` (`℃`)、轻掺方阻 `boron_sheet_res` (`Ω/sq`) | `940~960 ℃` / `135~145 Ω/sq` | `930~970 ℃` / `130~155 Ω/sq` |
| `ST-03` | 激光SE掺杂 | `OPC UA` | `2.0 Hz` | 激光功率 `se_laser_power` (`W`)、扫描频率 `se_freq` (`kHz`) | `55~65 W` / `95~105 kHz` | `52~68 W` / `90~110 kHz` |
| `ST-04` | PECVD隧穿氧化与多晶硅沉积 | `OPC UA` | `1.0 Hz` | 氧化时间 `pecvd_ox_time` (`s`)、腔室压力 `chamber_pressure` (`Pa`)、界面层厚度 `IPLT` (`nm`) | `95~115 s`（最优 `105 s`）/ `120~140 Pa` / `1.2~1.8 nm` | `90~120 s` / `110~150 Pa` / `1.0~2.0 nm` |
| `ST-05` | 高温后退火 | `OPC UA` | `1.0 Hz` | 后退火温度 `AT` (`℃`)、氮气流量 `n2_flow` (`slm`) | `915~930 ℃` / `18~22 slm` | `910~935 ℃` / `15~25 slm` |
| `ST-06` | 丝网印刷与烧结 | `MQTT` | `2.0 Hz` | 刮刀压力 `print_pressure` (`N`)、烧结峰值温度 `firing_peak_temp` (`℃`) | `70~90 N` / `785~805 ℃` | `60~100 N` / `770~820 ℃` |
| `ST-07` | IV测试与EL终检 | `MQTT` | `1.0 Hz` | 转换效率 `Eff` (`%`)、开路电压 `Voc` (`mV`)、填充因子 `FF` (`%`)、良率 `yield_rate` (`%`) | `Eff 25.0~26.3%`（均效 `26.12%`）、`Voc 725~740 mV`、`Jsc 41.2~42.3 mA/cm²`、`FF 84.5~85.6%`、`良率 ≥98.2%` | `Eff ≥25.0%`、`良率 ≥97.0%` |

*(数值来源：开题报告文献 `[1]` Zhou et al. *Adv. Mater.* 2024、`[2]` 吴晓钟 2025、`[3]` 王皓正等 2025。)*

### 4.2 效率预测输入特征字典（17 维开源特征 + 5 维量产扩展特征）

后端预测接口、前端表单及特征说明必须完整涵盖 Zhou 等（2024）的 17 维特征，并附加 5 维量产关键工艺参数：

| 类别 | 字段代码 | 中文名称 | 类型 | 取值范围 / 类别选项 | 量产默认值 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| 结构定义 | `CT` | 电池类型 | 分类 | `n`, `p`, `n-mc-Si` | `n` |
| 结构定义 | `PN` | PN结位置 | 分类 | `Front`, `Rear` | `Front` |
| 结构定义 | `IBC` | IBC结构 | 分类 | `No`, `Yes` | `No` |
| 结构定义 | `DS` | 双面TOPCon结构 | 分类 | `No`, `Yes` | `No` |
| 硅片基底 | `CSIT` | 硅片厚度 (`μm`) | 数值 | `145 ~ 400` | `155`（量产薄片）/`270`（文献高效） |
| 硅片基底 | `CSIR` | 硅片电阻率 (`Ω·cm`) | 数值 | `0.5 ~ 80`（量产常用 `0.8~2.5`） | `1.2` |
| 硅片基底 | `CSIO` | 晶体硅晶向 | 分类 | `(100)`, `(111)`, `unknown` | `(100)` |
| 硅片基底 | `CSIG` | 硅片生长方法 | 分类 | `CZ`, `FZ`, `mc` | `CZ` |
| 界面钝化层 | `IPLM` | 界面钝化层材料 | 分类 | `SiOx`, `AlOx`, `SiNx`, `other`, `unknown` | `SiOx` |
| 界面钝化层 | `IPLP` | 界面层制备方法 | 分类 | `PECVD`, `thermal`, `HNO3`, `UV-O3`, `N2O`, `ozone`, `wet-chem`, `ALD`, `other` | `PECVD` |
| 界面钝化层 | `IPLT` | 界面层厚度 (`nm`) | 数值 | `0 ~ 2.2`（量产推荐 `1.2~1.8`） | `1.5` |
| 多晶硅掺杂层 | `DOPD` | 掺杂层沉积方法 | 分类 | `PECVD`, `LPCVD`, `HWCVD`, `PVD`, `other` | `PECVD` |
| 多晶硅掺杂层 | `DOPT` | 掺杂层厚度 (`nm`) | 数值 | `6 ~ 450`（量产推荐 `100~180`） | `135` |
| 多晶硅掺杂层 | `DOPM` | 掺杂方法 | 分类 | `in-situ`, `ion-impl`, `POCl3`, `BBr3`, `spin-on`, `other` | `in-situ` |
| 多晶硅掺杂层 | `DOPA` | 额外掺杂 | 分类 | `No`, `C`, `O`, `N`, `other` | `No` |
| 热处理 | `AT` | 高温后退火温度 (`℃`) | 数值 | `580 ~ 1050`（量产锁定 `915~930`） | `922` |
| 优化工艺 | `HM` | 氢化方法 | 分类 | `H-rich layer`, `FGA`, `RPHP`, `plasma`, `No` | `H-rich layer` |
| **量产扩展** | `se_laser_power` | SE激光功率 (`W`) | 数值 | `45 ~ 75`（量产锁定 `55~65`） | `60` |
| **量产扩展** | `boron_sheet_res` | 硼扩轻掺方阻 (`Ω/sq`) | 数值 | `110 ~ 180`（量产推荐 `135~145`） | `140` |
| **量产扩展** | `pecvd_ox_time` | PECVD隧穿氧化时间 (`s`) | 数值 | `70 ~ 140`（量产锁定 `95~115`） | `105` |
| **量产扩展** | `front_grid_count` | 前表面细栅数量 (`根`) | 数值 | `160 ~ 210`（常用 `172/184/196`） | `184` |
| **量产扩展** | `firing_peak_temp` | 烧结峰值温度 (`℃`) | 数值 | `750 ~ 840`（量产推荐 `785~805`） | `795` |

**模型输出指标（4项）**：`Eff`（转换效率 `%`）、`Voc`（开路电压 `mV`）、`Jsc`（短路电流密度 `mA/cm²`）、`FF`（填充因子 `%`）。

### 4.3 机理一致的 Phase 1 代理计算与 SHAP 分解规则（`mock/physics_model.py`）

为了让前端调参、SHAP 解释图与 IPSO 寻优具备**真实的物理响应**（而非死数据或随机乱跳），请按如下可解释二次惩罚/增益结构实现代理函数：

- 设基准量产电池指标：`base_eff = 26.22 (%)`、`base_voc = 738.0 (mV)`、`base_jsc = 41.80 (mA/cm²)`、`base_ff = 85.40 (%)`。
- 各特征相对于最优点产生平滑可加的贡献项 `Δeff_i`（同时直接作为该特征的 **Phase 1 Mock SHAP 值**，保证满足可加性 `Eff = baseline + Σ shap_i`！）：
  - `AT`（最优 `922 ℃`）：`-0.00055 * (AT - 922)**2`（超 945℃ 时额外衰减加剧，模拟隧穿氧化层失效与金属复合）；
  - `pecvd_ox_time`（最优 `105 s`）：`-0.00048 * (t - 105)**2`（低于 90s 钝化不足大幅扣分）；
  - `IPLT`（最优 `1.55 nm`）：`-0.38 * (IPLT - 1.55)**2`；
  - `se_laser_power`（最优 `60 W`）：`-0.0028 * (P - 60)**2`（过高易引发激光热损伤与隐裂）；
  - `boron_sheet_res`（最优 `140 Ω/sq`）：`-0.00035 * (R - 140)**2`；
  - `front_grid_count`（最优 `184 根`）：`-0.00030 * (G - 184)**2`（主要影响 `FF`）；
  - `firing_peak_temp`（最优 `795 ℃`）：`-0.00028 * (T - 795)**2`；
  - `CSIR`：`<= 1.45` 时贡献 `+0.08`，超出后按 `-0.04 * min(CSIR - 1.45, 10)` 衰减（对齐 Zhou et al. 决策树规则）；
  - `DOPT`（最优 `135 nm`）：`-0.000018 * (DOPT - 135)**2`；
  - `CSIT`（参考 `155~300 μm`）：轻微单调/平缓项 `+0.0012 * (min(CSIT, 280) - 155) / 100`；
  - 分类变量项：`IPLM == "SiOx"` `+0.05`（其他 `-0.08`），`CSIO == "(100)"` `+0.04`（其他 `-0.05`），`HM == "H-rich layer"` `+0.04`，`CSIG == "FZ"` `+0.05`，`DOPD in ("PECVD","LPCVD")` `+0.03` 等。
- 最终输出裁剪在合理物理边界：`Eff ∈ [20.5, 26.5]`、`Voc ∈ [660, 745]`、`Jsc ∈ [38.0, 43.0]`、`FF ∈ [76.0, 86.0]`。
- `Voc / Jsc / FF` 与各工艺偏离同步联动（如氧化不足/退火超温主要拖累 `Voc`；细栅与激光功率偏离主要拖累 `FF`；晶向/硅片厚度/多晶硅寄生吸收主要影响 `Jsc`）。
- **SHAP 基线约定**：返回 `base_value = 25.45`（训练集平均水平），使正负向柱状图既有正贡献也有负贡献，清晰反映当前批次相对平均水平的增益来源。

### 4.4 轻量化 AAS JSON 子模型载荷示例（模块 02 展示）

```json
{
  "aas_id": "urn:topcon:line1:station:ST-05",
  "station_code": "ST-05",
  "station_name": "高温后退火",
  "protocol": "OPC UA",
  "endpoint": "opc.tcp://127.0.0.1:4840/topcon/st05",
  "batch_id": "TC-20251224-001",
  "timestamp": "2025-12-24T10:15:32+08:00",
  "submodel": {
    "idShort": "ProcessTelemetry",
    "elements": [
      { "tag": "AT", "label": "后退火温度", "value": 922.4, "unit": "℃", "status": "NORMAL" },
      { "tag": "n2_flow", "label": "氮气流量", "value": 20.1, "unit": "slm", "status": "NORMAL" }
    ]
  }
}
```

### 4.5 预置 12 个批次规则（含 3 个高仿真异常溯源批次）

启动时预置 `12` 个批次（`TC-20251220-001` ~ `TC-20251224-003`），其中 **9 个正常批次**（`Eff 25.85%~26.22%`，`良率 98.1%~99.3%`），**3 个典型异常批次**，确保模块 06 的根因比对一目了然：

| 批次号 | 异常类型 | 前道漂移特征 | 终端表现（IV + EL） | 自动溯源提示工位 |
| :--- | :--- | :--- | :--- | :--- |
| `TC-20251222-002` | **退火超温漂移** | `ST-05` 后退火温度 `AT` 均值升至 **`948.6 ℃`**（上限 `935 ℃`） | `Eff = 25.18%`、`Voc = 716.4 mV`、良率 `93.4%`、**`黑斑`占比显著升高** | `ST-05 高温后退火` |
| `TC-20251223-003` | **激光/印刷应力异常** | `ST-03` 激光功率升至 **`71.5 W`**（上限 `68 W`）、`ST-06` 刮刀压力达 **`108.2 N`**（上限 `100 N`） | `Eff = 25.34%`、`FF = 83.1%`、良率 `92.8%`、**`隐裂`与`断栅`占比显著升高** | `ST-03 激光SE掺杂`、`ST-06 丝网印刷与烧结` |
| `TC-20251224-002` | **氧化时间不足** | `ST-04` PECVD 氧化时间降至 **`81.2 s`**（下限 `90 s`）、`IPLT` 偏薄 **`0.98 nm`** | `Eff = 25.06%`、`Voc = 711.2 mV`、良率 `94.6%`、边缘局部**`黑斑` / `虚焊`**偏多 | `ST-04 PECVD隧穿氧化与多晶硅沉积` |

### 4.6 程序化拟真 EL 样本图生成规范（`mock/el_generator.py`）

后端启动时若 `mock/el_samples/` 为空，使用 `Pillow` + `NumPy` 自动生成 **12 张 `640×640` 灰度/微青灰调太阳能电池片 EL PNG 图像**（含正常片 4 张、隐裂片 3 张、断栅片 2 张、黑斑片 2 张、混合多缺陷片 1 张）：
- 拟真背景：深灰底色叠加 `9~12` 条主栅暗带、均匀细栅线条、轻度低照度不均暗角与微弱晶粒高斯噪声（模拟真实 EL 暗场）；
- 缺陷绘制并同步记录精确边界框 `[x, y, w, h]` 与类别标签：
  - `micro_crack`（**隐裂**）：暗色折线分叉细裂纹；
  - `broken_grid`（**断栅**）：局部细栅/主栅断裂形成的暗色条带矩形区；
  - `dark_spot`（**黑斑**）：径向渐变低亮度暗核斑块；
  - `poor_soldering`（**虚焊**）：主栅沿线局部发黑虚接带状区；
- 同时支持 API 参数返回 `sci_enhanced=true` 的增强版预览图（如基于对比度拉伸/局部直方图均衡的模拟 `SCI` 低照度增强效果），方便模块 05 演示“低照度增强前后对比”。

---

## 五、核心数据模型与第二阶段三库映射

| 实体模型 | 关键字段 | 第二阶段存储映射 |
| :--- | :--- | :--- |
| `User` | `id, username, display_name, role (engineer/inspector/admin), status, created_at` | `MySQL` (`sys_user`) |
| `ProcessStation` | `code, name, protocol, endpoint, sample_hz, status, tags[]` | `MySQL` (`mes_station`, `mes_sensor_tag`) |
| `ThresholdRule` | `id, station_code, tag, label, unit, min_val, max_val, warn_min, warn_max, enabled` | `MySQL` (`cfg_threshold_rule`) |
| `BatchRecord` | `batch_id, wafer_count, product_model, started_at, ended_at, status (NORMAL/ABNORMAL), recipe_params{}, measured_eff, measured_voc, measured_jsc, measured_ff, yield_rate` | `MySQL` (`mes_batch_ledger`) |
| `TimeSeriesPoint` | `batch_id, station_code, tag, value, unit, timestamp` | **`InfluxDB`** (`measurement=topcon_telemetry`) |
| `StationWindowSummary` | `batch_id, station_code, tag, mean_val, min_val, max_val, range_val, std_val, is_out_of_range` | `MySQL` (`dws_batch_station_summary`) |
| `AlarmEvent` | `id, batch_id, station_code, tag, value, threshold_desc, level (WARN/CRITICAL), status (OPEN/ACK), created_at` | `MySQL` (`alm_event`) + **`Redis`**（实时计数） |
| `PredictionRecord` | `id, batch_id, input_params{}, pred_eff, pred_voc, pred_jsc, pred_ff, base_value, shap_values[], model_name, created_by, created_at` | `MySQL` (`ai_prediction_record`) |
| `OptimizationTask` | `task_id, status (PENDING/RUNNING/DONE), progress, target_eff, bounds{}, algo_config{}, convergence_ipso[], convergence_pso[], top_recipes[], created_at` | `MySQL` (`ai_optimization_task`) + **`Redis`**（任务进度缓存） |
| `ElInspectionRecord` | `id, batch_id, image_name, image_url, enhanced_url, width, height, defect_count, primary_class, status (AUTO/REVIEWED), boxes[], created_at` | `MySQL` (`el_inspection_record`, `el_defect_box`) |

---

## 六、六大核心功能模块详细规格与 REST API 契约

### 6.1 模块 01：`用户权限与基础配置模块`（`/config`）

- **页面内容与交互**：
  1. **登录页（`/login`）**：账号密码登录，并提供三类演示角色的一键填充按钮（无需记忆密码即可快速切换体验）：
     - 系统管理员：`admin / admin123`（全部权限 + 用户/工位/阈值增删改）
     - 工艺工程师：`engineer / eng123`（监控、预测、寻优、溯源全部权限，可查配置）
     - 质检员：`inspector / qa123`（EL 质检上传与人工复核、批次溯源、监控查看）
  2. **Tab 1 — 用户与角色权限**：用户列表、新增/启停用用户、三类角色权限矩阵展示。
  3. **Tab 2 — 工序站点与测点维护**：展示 `ST-01`~`ST-07` 工位协议类型、模拟连接地址、采样率与下属传感器测点列表，支持新增/编辑测点与启停状态。
  4. **Tab 3 — 告警阈值配置**：行内/弹窗编辑各测点正常上下限与预警上下限；**修改阈值后保存，模块 02 的时序参考线与越界告警判断必须立即生效**（真实联动）。

### 6.2 模块 02：`数据接入与产线实时监控模块`（`/monitor`，默认首页）

- **页面内容与交互**：
  1. **顶部 KPI 概览条**：在线工位 `7/7`、今日加工批次、当前平均转换效率 `%`、综合良率 `%`、待处理告警数（红标）。
  2. **采集通道状态区**：MQTT 与 OPC UA 模拟接入卡片（在线状态、采样频率、累计消息数），点击“查看 AAS 载荷”打开右侧抽屉展示最新 JSON 子模型。
  3. **工位实时时序曲线（ECharts 折线图）**：支持切换工位（`制绒 / 硼扩 / 激光SE / PECVD / 高温退火 / 丝网印刷`）与测点，**叠加阈值上下限虚线（`markLine`）**，提供“开启/暂停 2 秒模拟刷新”开关与“注入一次超温异常脉冲”演示按钮（方便现场演示告警触发）。
  4. **阈值越界告警列表**：展示告警批次、工位、测点、实测值、阈值范围与等级，支持点击“确认处理”或“追溯该批次”（携带 `batch_id` 跳到模块 06）。
  5. **MES 批次台账表**：按批次号/状态筛选，支持新增批次、CSV 导入与 CSV 导出，行操作一键跳转“预测”或“全链条溯源”。

### 6.3 模块 03：`转换效率预测与特征解释模块`（`/predict`）

- **页面内容与交互**：
  1. **参数录入区（左侧/上方）**：支持下拉选择已有 `batch_id` 一键载入配方，或手动修改核心量产参数（`AT`, `pecvd_ox_time`, `IPLT`, `se_laser_power`, `boron_sheet_res`, `front_grid_count`, `firing_peak_temp`, `CSIR`, `DOPT`, `CSIT`），折叠面板内展开其余结构/工艺分类变量（完整涵盖 17+5 维）。点击“运行效率预测”调用后端。
  2. **预测结果 KPI 卡片**：展示 `Eff (%)`、`Voc (mV)`、`Jsc (mA/cm²)`、`FF (%)` 及相对产线基线的 `Δ` 涨跌值。
  3. **SHAP 特征贡献图（ECharts 横向正负条形图）**：清晰区分正向提升因子（蓝/绿，向右）与负向拖累因子（红/橙，向左），悬停展示“当前参数值 / 贡献百分点（如 `-0.39%`）/ 优化方向建议”，并标注基准预测值 `base_value`。
  4. **模型性能对照表 + 柱状图**：展示 `Linear Regression / Random Forest / MLP / XGBoost` 四类模型在 405 组真集基准与扩展测试集上的 `RMSE / MAE / R²`（Phase 1 预置合理基准对照数据，标注“Phase 1 基准对照数据”提示，Phase 2 替换为实测输出）。
  5. **历史预测记录表**：支持点击查看任意历史记录对应的 SHAP 图。

### 6.4 模块 04：`工艺参数寻优与配方推荐模块`（`/optimize`）

- **页面内容与交互**：
  1. **寻优条件配置面板**：
     - 目标转换效率 `target_eff`（如 `26.20%`）；
     - 可调参数物理约束上下界（**默认值锁定在量产窗口**：`AT: 915~930 ℃`、`SE激光功率: 55~65 W`、`PECVD氧化时间: 95~115 s`、`IPLT: 1.2~1.8 nm`、`硼扩方阻: 135~145 Ω/sq`、`细栅数: 172~196 根`）；
     - IPSO 参数设置：`粒子数`（默认 `30`）、`最大迭代次数`（默认 `40`）、`早停阈值`、`对比基础 PSO`。
  2. **异步任务进度条**：点击“启动 IPSO 反向寻优”，后端后台线程执行真实 NumPy `PSO` 与 `IPSO`（线性递减惯性权重 + 自适应加速因子）迭代并更新任务进度，前端轮询展示进度直到完成。
  3. **收敛曲线图（ECharts）**：同图对比 `基础 PSO` 与 `改进 IPSO` 随迭代次数的最优预测效率收敛轨迹，直观展示 IPSO 收敛更快且终值更优。
  4. **Top-3 推荐配方卡片与对比表**：展示推荐参数组合、预期效率、较当前基线增益 `ΔEff`、约束满足标识（全部 `合规`），提供“**回填至预测页验证**”按钮（带参数跳转到模块 03 自动重算 SHAP）与“保存为配方模板”。
  5. **历史寻优任务记录表**。

### 6.5 模块 05：`EL 图像在线质检与统计模块`（`/el-inspect`）

- **页面内容与交互**：
  1. **检测输入区**：三选一模式——`内置样本库选取`（12 张拟真 PNG 样本图）、`本地图像上传`（支持拖拽 JPG/PNG 并关联 `batch_id`）、`按批次批量检测`。
  2. **交互式 Canvas 检测标注器（`ElCanvasViewer.vue`）**：
     - 原图与 `SCI 低照度增强` 对比切换开关；
     - 按缺陷类别以不同颜色边框与标签渲染 `[x, y, w, h]` 目标框与置信度：
       - `隐裂 (micro_crack)`：红色 `#DC2626`
       - `断栅 (broken_grid)`：橙色 `#EA580C`
       - `黑斑 (dark_spot)`：黄色/琥珀 `#D97706`
       - `虚焊 (poor_soldering)`：蓝色 `#2563EB`
     - 悬停/点击目标框高亮对应右侧缺陷列表项。
  3. **质检员人工复核面板**：可对每个检出框执行 `确认缺陷`、`标记误报`、`修改缺陷类别`，并可提交“整图复核完成”；修改结果持久化至后端并动态更新统计图。
  4. **批次质量统计图表（ECharts）**：批次良率柱状/折线趋势图（含 `98.2%` 目标线）+ 各类缺陷数量与占比饼图/条形图。

### 6.6 模块 06：`批次全链条溯源与联动分析模块`（`/trace`）

- **页面内容与交互**：
  1. **批次检索与异常快捷标签**：下拉或输入 `batch_id`（快捷标注出 3 个异常批次红色 Tag 供一键演示）。
  2. **全链条工序状态时间线**：横向 `el-steps` / 卡片链展示 `ST-01 制绒 → ST-02 硼扩 → ST-03 激光SE → ST-04 PECVD → ST-05 退火 → ST-06 丝印 → ST-07 IV/EL`，正常工位绿标、参数波动超限工位红标警示。
  3. **异常波动诊断提示卡片**（核心亮点）：自动将当前批次各工位时序摘要（均值/极差/标准差）与正常批次参考区间对比，列出**疑似波动工位、偏离方向与幅度、以及可能引发的终端缺陷类型**（例如：`ST-05 高温后退火均温 948.6℃，超出正常上限 18.6℃，与本批次黑斑缺陷率偏高高度吻合`），并提供一键跳转“参数寻优”重新推荐工艺窗口。
  4. **三联对照面板**：
     - 左侧：MES 工艺配方与关键工位时序摘要对照表（`均值 / 极差 / 标准差 / 正常区间 / 状态`）；
     - 中间：实测 vs 预测 IV 指标雷达/分组柱状对比图（`Eff / Voc / Jsc / FF`）及局部关键特征 SHAP；
     - 右侧：该批次关联 EL 质检缩略图、缺陷类别分布与良率结果。
  5. **导出溯源报告**：支持导出该批次完整 JSON / CSV 追溯记录，并提供“打印追溯报告”视图（`window.print()` 友好样式）。

### 6.7 RESTful API 契约总表（前缀 `/api/v1`）

| 模块 | 方法 | 路径 | 功能说明 |
| :--- | :---: | :--- | :--- |
| 01 认证 | `POST` | `/auth/login` | 登录并返回 Token 与用户信息 |
| 01 认证 | `GET` | `/auth/me` | 获取当前登录用户信息与权限 |
| 01 认证 | `POST` | `/auth/switch-role` | 演示模式快速切换角色（Phase 3 收敛为仅管理员或移除） |
| 01 配置 | `GET/POST/PUT` | `/config/users`、`/{user_id}` | 用户列表、新增与状态/角色修改 |
| 01 配置 | `GET/POST/PUT` | `/config/stations`、`/{station_code}` | 工序工位与传感器测点配置维护 |
| 01 配置 | `GET/PUT` | `/config/thresholds`、`/{rule_id}` | 参数告警上下限配置（联动监控告警） |
| 02 监控 | `GET` | `/monitor/overview` | 顶部 KPI 统计、通道状态、活跃告警数 |
| 02 监控 | `GET` | `/monitor/aas/{station_code}` | 获取指定工位最新 AAS JSON 子模型载荷 |
| 02 监控 | `GET` | `/monitor/timeseries?station_code=&tag=&points=40` | 获取工位时序点列及当前告警阈值线 |
| 02 监控 | `POST` | `/monitor/simulate-anomaly` | 注入一次模拟超限波动并生成告警（演示用） |
| 02 监控 | `GET` | `/monitor/alarms?status=` | 查询告警列表 |
| 02 监控 | `POST` | `/monitor/alarms/{alarm_id}/ack` | 确认处理告警 |
| 02 台账 | `GET/POST` | `/batches` | 批次台账查询（分页/筛选）与新增 |
| 02 台账 | `GET/POST` | `/batches/export`、`/batches/import` | 批次台账 CSV 导出 / 导入 |
| 03 预测 | `POST` | `/predict/run` | 提交 17+5 维特征，返回 `Eff/Voc/Jsc/FF` + `base_value` + `shap_values` |
| 03 预测 | `GET` | `/predict/models/metrics` | 返回四模型 `Linear/RF/MLP/XGBoost` 对照指标 |
| 03 预测 | `GET` | `/predict/history` | 获取历史预测记录列表 |
| 04 寻优 | `POST` | `/optimize/tasks` | 创建异步 `IPSO/PSO` 反向寻优任务，返回 `task_id` |
| 04 寻优 | `GET` | `/optimize/tasks`、`/{task_id}` | 轮询任务进度、双算法收敛曲线与 Top-3 推荐配方 |
| 05 EL | `GET` | `/el/samples` | 获取内置 12 张拟真 EL 样本列表与元数据 |
| 05 EL | `GET` | `/el/images/{filename}?enhanced=false` | 读取样本/上传 EL 图像，可选模拟 `SCI` 低照度增强 |
| 05 EL | `POST` | `/el/inspect/sample` | 对内置样本执行检测并返回框与置信度 |
| 05 EL | `POST` | `/el/inspect/upload` | 上传单张图像并关联 `batch_id` 执行检测 |
| 05 EL | `POST` | `/el/inspect/batch/{batch_id}` | 模拟对某批次执行批量抽检入库 |
| 05 EL | `PUT` | `/el/records/{record_id}/review` | 保存质检员人工复核结果（确认/误报/改类别） |
| 05 EL | `GET` | `/el/stats` | 返回批次良率趋势与缺陷分类汇总统计 |
| 06 溯源 | `GET` | `/trace/{batch_id}` | 返回全链条工位摘要、配方、IV 预测对比、EL 结果及疑似异常工位诊断 |
| 06 溯源 | `GET` | `/trace/{batch_id}/export?format=json\|csv` | 导出指定批次完整溯源记录 |

---

## 七、第一阶段交付验收清单（Definition of Done）

外部模型完成第一阶段代码后，请逐项核验以下条件：

- [ ] **目录隔离合规**：全部代码位于 `c:\Users\mcymn\Desktop\gradu\topcon-platform\`；根目录原有 `.docx`、`.pptx`、`paper/`、`*.md` 无任何改动。
- [ ] **零依赖启动**：不安装 MySQL / InfluxDB / Redis / CUDA，仅通过 `uvicorn app.main:app --reload --port 8000` 与 `npm run dev` 即可完整启动；`/docs`（FastAPI Swagger）正常打开。
- [ ] **联调零报错**：浏览器 Console 无未捕获 JS 异常，网络面板无 404 / 500 / CORS 跨域报错。
- [ ] **模块 01 验收**：登录、三类角色切换、修改阈值后保存并刷新页面数据不丢失，且模块 02 阈值线与告警同步变化。
- [ ] **模块 02 验收**：MQTT/OPC UA 状态卡片与 AAS 抽屉正常展示；曲线动态刷新、暂停、注入异常告警、确认告警与批次台账 CSV 导出均正常。
- [ ] **模块 03 验收**：按批次载入或将 `AT` 调至 `950℃` / `pecvd_ox_time` 调至 `80s` 后重新预测，效率与 `Voc` 合理下降且 ECharts SHAP 图动态出现明显负向拖累条。
- [ ] **模块 04 验收**：在锁定窗口内运行寻优，进度条推进完成后展示 `PSO vs IPSO` 收敛曲线与 Top-3 合规配方，点击“回填预测”可跳转模块 03 验证。
- [ ] **模块 05 验收**：内置 12 张 EL 灰度样本可正常加载，Canvas 边界框位置精准贴合图像缺陷；`SCI 增强对比`切换生效；支持本地图片上传与人工复核修改并更新统计饼图/良率图。
- [ ] **模块 06 验收**：选择预置的 3 个异常批次（如 `TC-20251222-002`）时，能准确标红异常工位并提示退火超温/氧化不足/激光与压力偏高的根因关联；支持导出 JSON/CSV 追溯报告。
- [ ] **架构可扩展性**：所有 API 路由仅依赖 Service 与 Repository 抽象接口，不直接在路由里写死 Mock 数组，确保第二阶段可平滑切换至真实 `InfluxDB + MySQL + Redis` 与训练模型。

---

## 八、第二阶段无缝衔接预留清单

在第二阶段开始前，仅需提前准备好以下外部资源即可平滑替换 Mock 层：

1. **开源 405 组 TOPCon 数据集**：`https://github.com/zhou4256/TOPCon`（对应文献 `[1]` Zhou et al., *Adv. Mater.*, 2024）。
2. **公开光伏 EL 缺陷数据集**：`ELPV` 数据集或包含隐裂/断栅/黑斑/虚焊边界框标注的太阳能电池片 EL 公开集（按 `7:2:1` 划分）。
3. **本地或 Docker 数据库服务**：`MySQL 8.0`、`InfluxDB 2.x`、`Redis 7.x`，在 `backend/app/core/config.py` 中增加 `STORAGE_MODE=db` 与 `MODEL_MODE=real` 环境变量开关即可。
