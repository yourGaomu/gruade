# 实验数据与参考资料目录（`project/material`）

本目录集中存放本课题（《多源异构数据融合驱动的 TOPCon 量产全链条 AI 优化平台设计与实现》）所需的全部实验数据来源与边界配置文件，严格对应开题答辩汇报中的三类数据分工。

---

## 目录总览与数据来源

| 目录 | 对应课题数据来源 | 用途分工 | 实测规模与校验状态 |
| :--- | :--- | :--- | :--- |
| `01_TOPCon_405_Zhou2024/` | **数据来源一**：开源真实 TOPCon 器件基准集（Zhou 等, 2024, *Advanced Materials*） | 独立用于 **效率预测对比**（Linear / RF / MLP / XGBoost）与 **SHAP 可解释分析** | `raw_data 11.30.xlsx`：**405 组真实器件 × 26 列**（含 `VOC` / `JSC` / `FF` / `Eff` 及文献来源）；含关联规则表 `rules_df_final 11.30.xlsx` 与分析代码 `final_code_20231130.ipynb` |
| `02_TOPCon_Simulation_Spec/` | **数据来源二**：机理约束仿真流物理边界规范（吴晓钟, 2025；王皓正等, 2025） | 指导后续 Python（`paho-mqtt` / `asyncua`）仿真脚本推送多速率传感流，并为 **IPSO 反向寻优** 提供合法物理上下界（**不用于刷模型精度**） | `process_windows_spec.json`：SE 激光 `55~65 W`、轻掺方阻 `140 Ω/sq`、细栅 `184 根`、PECVD 氧化 `~105 s`、后退火 `915~930 °C` |
| `03_PV_EL_Datasets/elpv-dataset/` | **数据来源三（分类基准）**：`zae-bayern/elpv-dataset` | 公开标准光伏 EL 单电池灰度图分类/缺陷识别基准（含缺陷概率与单/多晶类型标签） | **2,624 张** PNG（300×300）+ `labels.csv`（2,624 行） |
| `03_PV_EL_Datasets/PVEL-AD/` | **数据来源三（目标检测主集）**：`PVELAD-2021-Expanding`（基于 `binyisu/PVEL-AD` 扩展） | 独立用于 **改进 YOLOv8（SCI / SPD / S-BFPN / MPDIoU）检测与消融实验**（直接 YOLO 格式边界框标注） | **11,937 张**图像 + **11,936 份** YOLO 标签 + `classes.txt`（共 **19,819 个缺陷框**）；另附 `scripts/` 官方评估脚本 |

> **验证原则提醒（模型评估解耦、系统链路耦合）**
> 效率预测与 EL 缺陷检测模型的训练、消融与评估指标**只使用公开真实数据集**（`01_TOPCon_405_Zhou2024` 与 `03_PV_EL_Datasets`）；`02_TOPCon_Simulation_Spec` 驱动的仿真流**仅用于联调采集、三库混合存储、IPSO 约束接口与 Web 批次追溯链路**。

---

## 各数据集详情与官方出处

### 1. `01_TOPCon_405_Zhou2024/`
- **论文**：Zhou J, Jacobsson T J, Wang Z, et al. *Data-driven tunnel oxide passivated contact solar cell performance analysis using machine learning*[J]. Advanced Materials, 2024, 36(14): e2309351.
- **官方仓库**：`https://github.com/zhou4256/TOPCon`
- **已下载文件**：
  - `raw_data 11.30.xlsx`（66,772 bytes）— Sheet2 共 406 行（1 行表头 + 405 条真实器件记录）× 26 列
  - `rules_df_final 11.30.xlsx`（12,418 bytes）— Apriori 关联规则结果表
  - `final_code_20231130.ipynb`（4,098,752 bytes）— 原文 Jupyter Notebook 分析代码

### 2. `02_TOPCon_Simulation_Spec/`
- **边界来源文献**：
  - 吴晓钟. 《n型TOPCon太阳电池选择性发射极量产技术研究》[D]. 南昌大学, 2025.
  - 王皓正, 林文杰, 彭梦云, 等. 《隧穿层和后退火温度对PECVD法制备的TOPCon钝化性能影响的研究》[J]. 太阳能学报, 2025, 46(11): 193-199.
- **文件**：`process_windows_spec.json`（2,222 bytes）

### 3. `03_PV_EL_Datasets/elpv-dataset/`
- **官方仓库**：`https://github.com/zae-bayern/elpv-dataset`
- **内容**：`elpv-dataset-master/src/elpv_dataset/data/` 下含 **2,624 张** 300×300 灰度 EL 图像及 `labels.csv`（列：图像路径、缺陷概率、硅片类型 `mono`/`poly`）。

### 4. `03_PV_EL_Datasets/PVEL-AD/`
- **数据来源**：
  - 扩展 YOLO 版数据集（Apache-2.0）：`https://huggingface.co/datasets/MisakaMikoto128/PVELAD2021_Expanding`
  - 官方仓库及评估脚本：`https://github.com/binyisu/PVEL-AD`（另注：完整 36,543 张原版亦可通过该仓库 Google Drive 或申请表获取）
- **划分实测**（`PVELAD-2021-Expanding/`）：
  - `train/`：10,443 张图像 + 10,443 份 YOLO 标签
  - `valid/`：500 张图像 + 500 份 YOLO 标签
  - `test/`：994 张图像 + 994 份 YOLO 标签 + `classes.txt`
  - *注：如后续严格按开题报告 `7:2:1` 划分训练/验证/测试集，可在训练前从全部 11,937 张图重新随机分层切分。*
- **7 类缺陷 ID 映射与标注框数**（共 **19,819 个框**）：
  - `0`: `black_core`（黑心/黑斑）— 2,555 框
  - `1`: `crack`（隐裂）— 3,069 框
  - `2`: `finger`（断栅）— 4,588 框
  - `3`: `horizontal_dislocation`（横向位错）— 3,831 框
  - `4`: `short_circuit`（短路）— 2,867 框
  - `5`: `star_crack`（星形隐裂）— 541 框
  - `6`: `thick_line`（粗线）— 2,368 框
- **已下载辅助脚本**（`scripts/`）：
  - `README.md`、`AP50-5-95.py`、`get_gt_txt.py`、`horizontal_flipping.py`
