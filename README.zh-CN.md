# COMSOL Phononic Modeling Skill

[English](README.md) | **简体中文**

面向 COMSOL 声子晶体、声学超材料、弹性波晶体和拓扑声学研究的建模技能。

它把“理论模型看起来可行”推进为一条可复查的工程链：

```text
研究问题
→ 目标算符与可证伪条件
→ 正式三维物理模型
→ 确定性几何、selection 与模板
→ 小规模试跑和收敛检查
→ 有限元本征矢投影
→ 与证据强度相匹配的结论
```

> This repository provides an evidence-gated workflow for designing, auditing,
> and validating formal 3D COMSOL phononic models. The operational entry point
> is [`SKILL.md`](SKILL.md).

## 适用范围

本技能适用于：

- 三维声子晶体、声子/声学超材料和腔管网络；
- 压力声学、实体力学以及声固耦合模型；
- Bloch–Floquet 原胞、超胞、有限条带和有限器件；
- 能带、完整带隙、缺陷态、边缘态、TL/STL/IL 和局域模；
- Wannier–Stark ladder、Landau–Zener 转变及其有限元验证；
- 严格有限元本征矢投影、QGT、Wilson loop 和拓扑证据；
- COMSOL Java API、固定 MPH 模板、MATLAB/Python 驱动和 Batch 生产任务；
- 几何、周期配对、selection、网格、求解器、投影或证据边界故障诊断。

它不是现成的 `.mph` 模型集合，也不附带 COMSOL、MATLAB 或其许可证。仅调用本技能不会自动授权打开、构建、网格化、求解或保存模型。

## 核心建模思想

### 1. 先定义要证明什么，再画几何

先写出目标观测量、允许的近似和能够推翻当前假设的测试，再选择模型族。

| 研究目标 | 首选正式模型 |
|---|---|
| 体能带或完整带隙 | 三维周期原胞 + Eigenfrequency |
| 缺陷模、局域性或 Q | 三维超胞或有限缺陷腔 |
| 波导与弯折损耗 | 三维周期/有限波导 + 端口或辐射处理 |
| TL、STL、IL | 三维有限器件 + 真实流体区 + Port/PML/BEM |
| 静态 WSL 或避交叉 | 保留必要周期方向的三维有限梯度条带 |
| 动态 LZT | 已校准静态模型 + 原生有限元瞬态场和投影 |
| 边缘、铰链或角态 | 体原胞 + 按有限连接图生成的正确终止 |
| 体拓扑 | 覆盖所需参数空间的本征矢/projector 工作流 |

### 2. 正式交付统一使用真实三维物理

二维晶格坐标、截面草图、紧束缚模型和降阶模型可以用于设计、校准与诊断，但不能替代正式三维 COMSOL 主模型。

根据问题选择物理接口：

- 刚性腔管网络：Pressure Acoustics；
- 体弹性声子晶体：Solid Mechanics；
- 流固双向耦合：Pressure Acoustics + Solid Mechanics + Acoustic–Structure Boundary；
- PML/BEM：仅用于有限开放辐射问题，不用于周期本征频率原胞；
- Shell/Beam：只能作为明确标记的降阶对照。

### 3. 从目标算符映射到物理模块

不要只拟合频率曲线。先把目标哈密顿量或动力学算符分解为：

- onsite 项；
- 同胞与跨胞耦合；
- 长程耦合；
- 复相位、轨道或赝自旋结构；
- 边界项、损耗和外场项。

再为每一项指定物理实现和独立校准测试。例如，腔体共振控制 onsite，颈管或韧带控制耦合，Bloch 边界提供晶格平移相位。被动物理标量声压通道不能凭外观承担任意复跃迁；必须给出轨道双重态、辅助腔 Schur 补、合成维度、时变调制或其他真实机制。

本技能始终区分：

```text
色散相似
≠ 有效算符获得支持
≠ 严格算符复现
≠ 拓扑已证明
```

### 4. 几何必须实现正确的连接图

腔体、管路、杆件、蒙皮、管壁和缺陷都应具有真实三维体积。跨周期切口的连接也必须保留其完整物理邻接。

每次几何重建后都要重新检查：

- 流体域、固体域和材料域；
- 声固界面与湿表面；
- 周期 source/destination 面的面积、法向、平移和配对；
- Port、PML、积分域和投影域；
- 浮动体、重叠、狭长碎片、零厚度和制造间隙。

物理语义使用稳定命名 selection，不依赖会随几何变化的最终 entity ID。

### 5. 有限边界不能由周期模型盲目裁剪

直接裁剪周期腔管可能留下封闭的跨胞残管。它会引入额外声学容抗/惯抗或弹性质量/刚度，并不等价于“删除缺失邻居耦合”。

有限条带和器件应从有限连接图生成：

1. 只创建有限图中真实存在的连接；
2. 完整省略越过开放边界的连接；
3. 用预定物理外壁或终止封闭外侧；
4. 冻结内部单胞和体耦合；
5. 将边界 onsite/自能补偿与体参数分开；
6. 使用同一动量采样下的精确有限目标算符进行对照；
7. 检查局域性、投影体带隙、模式身份以及网格/尺寸收敛。

### 6. 静态 WSL、动态 LZT 和拓扑是不同结论

证据必须按顺序积累：

```text
零场校准
→ 静态 WSL ladder
→ 静态避交叉与态身份交换
→ 降阶模型动态候选
→ 原生有限元瞬态场求解
→ 瞬态解向量可靠提取
→ 随时间的有限元能带投影
→ 远带泄漏与动态 P_LZ
```

静态避交叉不是动态 LZT，ROM 概率不是原生有限元概率，瞬态求解完成也不等于投影完成。局域场、带隙、红色散点或参与率代理同样不能单独证明拓扑。

## 四层生产架构

```mermaid
flowchart LR
    A["Java 确定性模型生成器"] --> B["只读 MPH 模板<br/>manifest + readback"]
    B --> C["MATLAB/Python 科研驱动器<br/>参数、追踪、投影"]
    C --> D["Java / COMSOL Batch<br/>任务分块与 checkpoint"]
    D --> E["轻量结果、日志、证据契约"]
```

| 层级 | 职责 |
|---|---|
| Java 生成器 | 参数、三维几何、命名 selections、材料、物理、网格序列、Study/Solver 和固定结果节点 |
| MPH 模板 | 保存稳定模型树、固定 tag、版本、hash 和参数更新边界 |
| 科研驱动器 | 使用 job-local 模板副本，执行参数扫描、模态追踪、有限元投影和后处理 |
| Batch 生产任务 | 独立任务目录、参数块、日志、checkpoint、求解器门控和可恢复执行 |

几何尺寸或连接拓扑变化必须重建 Geometry、selections 和 Mesh；新增、删除或重命名模型节点必须回到 Java 层生成新模板版本。

## 严格有限元验证

频率排序不足以识别能带。在简并、避交叉或拓扑计算中，应使用 overlap、能量参与率、对称性和简并子空间追踪。

严格投影至少包括：

1. 用 `mphgetu` 提取完整复本征矢；
2. 用 `mphxmeshinfo` 读取 DOF 映射和坐标；
3. 与 `mphinterp` 或等价场采样交叉检查；
4. 构造并验证有限元质量/能量内积；
5. 对物理参考基做正交归一化；
6. 检查 Gram 条件数和 projector 的 Hermitian/幂等残差；
7. 检查投影权重是否在数值容差内落于 `[0,1]`；
8. 完成模式数、网格和参数网格收敛；
9. 然后才能计算 Wilson loop、QGT 或拓扑不变量。

## 求解器与证据门控

cuDSS 不能仅依据 DOF 或显存总量启用。GPU 路径要求：

```text
网格完成且质量通过
→ 固定模型/网格签名
→ 同一网格 cuDSS minimum-memory probe
→ 求解前读取实时空闲显存
→ required <= 0.85 × free 且签名一致
```

估算缺失、签名不一致或 GPU 查询失败时，保守回退 CPU MUMPS，并继续检查主机 RAM 和临时磁盘。

以下状态分别记录，不能相互代替：

```text
backend configured
backend actually used
matrix assembled
solve completed
results extracted
physics accepted
```

## 安装

将仓库克隆到 Codex skills 目录，并使用技能名 `comsol-phononic-modeling`：

### Windows PowerShell

```powershell
$phononicSkillDir = Join-Path $env:USERPROFILE ".codex\skills\comsol-phononic-modeling"
git clone https://github.com/tsukimori-dev/comsol-phononic-modeling-skill.git $phononicSkillDir
```

### macOS / Linux

```bash
git clone https://github.com/tsukimori-dev/comsol-phononic-modeling-skill.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/comsol-phononic-modeling"
```

如果目录已经存在，在该目录中执行 `git pull --ff-only` 更新。

## 使用示例

在请求中显式调用 `$comsol-phononic-modeling`。

```text
使用 $comsol-phononic-modeling，为三维 Kagome 腔管原胞设计
Bloch–Floquet 模型树、参数表、selection 规范和 build-only 验收门槛。
不要运行 COMSOL。
```

```text
使用 $comsol-phononic-modeling，审计这个有限条带是否错误保留了
跨胞封闭残管，并给出 canonical missing-neighbor 重建方案。
```

```text
使用 $comsol-phononic-modeling，检查当前 WSL/LZT 结果。
分别报告静态 ladder、避交叉、ROM 动力学、原生瞬态场和 FE 投影状态，
不要升级未通过的结论。
```

```text
使用 $comsol-phononic-modeling，为当前模型规划五点、两组模态数的
严格有限元 projector pilot，并写出失败即停止的条件。
```

## 阶段契约

[`assets/stage-contract.template.json`](assets/stage-contract.template.json) 默认采用 fail-closed 权限和 `PREPARED_NOT_RUN` 状态。

创建契约：

```bash
python scripts/create_stage_contract.py KAGOME_UC_BUILD contracts/kagome_uc_build.json --model-family "3D periodic Kagome unit cell" --mode build --target "deterministic geometry and readback"
```

验证契约：

```bash
python scripts/validate_stage_contract.py contracts/kagome_uc_build.json --json
```

如果契约中的 artifact 已记录路径、大小和 SHA-256，可增加文件校验：

```bash
python scripts/validate_stage_contract.py contracts/kagome_uc_build.json --check-files --json
```

验证器会阻止常见的越级声明，例如：

- 无权限却声称已构建、保存或求解；
- `PREPARED_NOT_RUN` 阶段包含执行成功标志；
- 未完成严格 FE projector 就声称算符复现；
- 未完成瞬态投影和远带泄漏门槛就声称动态 LZT；
- 没有体不变量、边界证据和尺寸收敛就声称体边对应；
- 使用已标记为 invalid、stale 或 superseded 的产物支持结论；
- 最终模型未经 hash 冻结和独立重开验证。

## 仓库结构

```text
.
├── SKILL.md                         # 技能入口与核心执行流程
├── README.md                        # 英文项目首页
├── README.zh-CN.md                  # 完整简体中文说明
├── agents/openai.yaml               # Codex UI 元数据
├── references/                      # 按任务加载的方法规范
├── assets/stage-contract.template.json
├── scripts/create_stage_contract.py
├── scripts/validate_stage_contract.py
└── tests/test_stage_contract_tools.py
```

重点参考资料：

- [`model-design-method.md`](references/model-design-method.md)：研究问题到模型族；
- [`3d-model-architecture.md`](references/3d-model-architecture.md)：四层架构、模板和 provenance；
- [`geometry-selections-and-mesh.md`](references/geometry-selections-and-mesh.md)：几何、selection、周期对和网格；
- [`theory-to-physical-operator.md`](references/theory-to-physical-operator.md)：理论算符到物理模块；
- [`bloch-bands-and-fe-projection.md`](references/bloch-bands-and-fe-projection.md)：能带追踪与严格 FE projector；
- [`wsl-lzt-and-topology.md`](references/wsl-lzt-and-topology.md)：WSL、LZT 与拓扑证据；
- [`finite-boundaries-and-devices.md`](references/finite-boundaries-and-devices.md)：有限边界和器件；
- [`solver-production.md`](references/solver-production.md)：生产求解与 GPU/CPU 门控；
- [`evidence-contract.md`](references/evidence-contract.md)：状态、权限与证据契约；
- [`failure-recovery.md`](references/failure-recovery.md)：最小判别测试与失败恢复。

## 本地验证

仓库中的契约工具只依赖 Python 标准库：

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python -m compileall -q scripts tests
```

当前测试覆盖 fail-closed 模板、权限一致性、模型保存门槛、同网格 cuDSS 门控、严格投影与动态 LZT 声明、invalid artifact、最终验收和几何-only 交付。

## 结论语言

推荐使用下列状态，而不是笼统地说“成功”：

```text
PLANNED
PREPARED_NOT_RUN
BUILT_NOT_MESHED
MESHED_NOT_SOLVED
SOLVED_NOT_EXTRACTED
EXTRACTED_NOT_VALIDATED
VALIDATED_WITH_SCOPE
PHYSICS_FAIL
FINALLY_ACCEPTED
```

模型生成、网格完成、求解完成、结果提取、物理验证和最终验收必须分别报告。

## License

[MIT License](LICENSE)
