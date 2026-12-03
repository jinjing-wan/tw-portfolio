# 用例级 / 模块级 HLD 书写规范与提示词（诺基亚 BOAM 风 · reST 原生）

> 本文沉淀「**用例级 / 模块级 HLD（Use Case / Module，诺基亚 BOAM 模板）**」的写法——
> 即**单个用例（UC）或单个模块（MOD）**如何写成一页可评审、可追溯、可测试的设计页。
> 这是 HLD 三层粒度里**最细的一层**，真实范本见你诺基亚 BOAM 的
> `RMgmtRp1EcprI_CarrierDeletion.rst` / `RNgmgtRp1Ecpri_DeleteTddSwitchingTiming.rst` 等（reST 源码）。
>
> 可作为可复用提示词直接喂给 AI，生成或重写同类页面。
>
> **语言主线 = reST（reStructuredText）**：本规范所有骨架、示例、提示词均以 reST 原生写法为准，
> 因为它严格对齐你的 BOAM 源文件，且本作品集主干文档（`company_doc_init.rst`、`methodology.rst`、
> `getting_started.rst` 等 14 个 `.rst`）本身就是 reST。
> **MyST / Markdown 写法作为备选附在每节末尾**，供想在 `.md` 里写的人参考（本仓库 `source_suffix` 两种都支持）。

---

## 0. 三层粒度对照（先定位本规范在哪一层）

| 粒度 | 标题前缀 | 读者 | 一页覆盖 | 语言主线 | 规范文件 |
| --- | --- | --- | --- | --- | --- |
| Release 级 | — | 架构师 / 集成主管 | 整栈分层与层间契约 | reST | `docs/02_design_docs/hld_r1.md` |
| 项目 / Epic 级 | — | 多部门干系人 | 一条高层级需求（HL） | MyST | `docs/feature/hld/hld_writing_guide.md` |
| **用例 / 模块级** | `UC:` / `MOD0:` | SW / RAN 工程师 | 单个用例或模块 | **reST** | **← 本文件** |

三层通过 **Feature ref / Req Ref / LL 编号** 挂钩：项目级 HL 拆出 LL；用例/模块级 HLD 挂某个 LL 或 Feature。
本规范是**最下钻一层**——它回答「这一个 UC 在正常流和异常流里，消息怎么走、报什么警、引哪个模块」。

---

## 1. 页面骨架总览（顺序固定，缺一节即不完整）

| # | 区块 | reST 写法 | 必填 | 作用 |
| --- | --- | --- | --- | --- |
| 1 | 隐式锚点 + 一级标题 | `.. _Anchor:` + `UC: ...` (`===`) | 必填 | 一页一个用例 / 模块 |
| 2 | 元数据表 | `.. csv-table::`（8 字段） | 必填 | Features Ref. / Req Ref. / Owner 等 |
| 3 | **Purpose** | `**Purpose:**`（粗体伪标题） | 必填 | 这个用例做什么（一句话） |
| 4 | **Actors** | `**Actors:**` | 必填 | 参与者清单 |
| 5 | **Preconditions** | `**Preconditions:**` | 必填 | 前置条件（无则 `N/A`） |
| 6 | **Triggers** | `**Triggers:**` | 必填 | 触发条件（被他用例触发就 `:ref:`） |
| 7 | **Description** | `**Description:**` + `.. uml::` | 必填 | 核心：内嵌 PlantUML 时序图 |
| 8 | **Post conditions** | `**Post conditions:**` | 必填 | 完成后的终态 |
| 9 | **Exceptions** | `**Exceptions:**`（`Exc all:`） | 必填 | 异常清单 |
| 10 | **Notes and Issues** | `**Notes and Issues:**`（`[Note n]`） | 标准必含 | 注释与待决项 |
| 11 | **References** | `**References:**` + `:ref:`/`:com:` | 必填 | 关联用例 / 模块 / 故障定义 |

> **哪些是「必须二级标题」**：第 3–9 共 7 节是**结构必填**（Preconditions / Triggers 无内容也保留写 `N/A`）；
> 第 11 节 References 是**容器必填**（至少列关联用例，无则 `N/A`）；第 10 节 Notes 在 BOAM 模板里每个用例都有，属**标准必含**，确无 note 才允许省略。
>
> ⚠️ **reST 关键约定**：BOAM 里 Purpose / Actors / Preconditions … 这些**不是真正的标题**，而是
> `**加粗伪标题**`（`**Purpose:**`）。它们**不进左侧 TOC**、不产生章节编号，只是页面内的视觉分段。
> 这是诺基亚 BOAM 的刻意设计：一页一个 UC，TOC 里只显示 H1，分区靠滚动。
> 如果你想要它们进 TOC，就改成真正的 `## Purpose` 标题（见各节末尾的 MyST 备选）。

---

## 2. Sphinx 索引创建（toctree + 锚点 + 跨页引用）

### 2.1 在 toctree 登记（导航 / 构建索引）
每个新 HLD 页**必须**在父级 `toctree` 里登记，否则不进站点导航、也不被 Sphinx 构建：

```rst
.. toctree::
   :maxdepth: 1

   feature/hld/overview
   feature/hld/boam_uc_hld_guide
   feature/hld/uc/rmgmt_carrier_deletion   <- 新增用例页在此登记
```

> reST 的 toctree 直接写路径（不带扩展名）；MyST 里写成 ```` ```toctree ```` 围栏（见 §3 末尾）。

### 2.2 页面锚点（供他页链接）
- 文件首行写 **隐式锚点** `.. _RMgmtRp1EcprI_CarrierDeletion:`（下划线前缀 + 冒号），即截图里的真实写法。
- 跨页引用用 **`:doc:`**（链到整页）或 **`:ref:`**（链到带锚点的节）：
  `:doc:`hld/overview`` 、 `:ref:`coam:RMgmt_CarrierDeletion``。
- 段内锚点：`:ref:` 指向目标文件里的隐式锚点 `.. _target:`；中文节名也能用 `.. _target:` 显式锚定，
  比依赖自动 slug 稳。

### 2.3 故障 / 模块交叉引用（reST 原生）
诺基亚原版混用 `:ref:`（跨页锚点）与 `:com:`（组件 / 公共引用）。本作品集保留 `:ref:`；
`:com:` 若未配置对应域可改为 `:doc:` 或普通链接。

---

## 3. 一级标题（H1）规范（reST 原生）

```rst
.. _RMgmtRp1EcprI_CarrierDeletion:

UC: eCPRI RP1 Radio Carrier Deletion (``RMgmtRp1EcprI_CarrierDeletion``)
========================================================================
```

- **命名**：`UC: <用例名>`（用例）或 `MOD0:` / `MODn:`（模块，`n` 为子模块序号）。
  例：`UC: eCPRI RP1 Radio Carrier Deletion`、`MOD0: eCPRI RP1 Radio Deleting TDD Switching Timing`。
- **隐式锚点**：首行 `.. _Anchor:`——截图里的真实写法，是 `:ref:` 跨页跳转的目标。
- **必填**，一页一个，全页唯一 H1（`===` 下划线长度 ≥ 标题长度）。
- 符号名用双反引号 `` ``RMgmtRp1EcprI_CarrierDeletion`` `` 渲染为行内代码（reST 行内代码 = 双反引号）。

> **MyST 备选**（写 `.md` 时）：不写 `.. _Anchor:` 行，靠文件名 + 标题 slug 定位；
> 若需稳定锚点，在标题上方写 `(anchor)=`（MyST 支持）。H1 用 `# UC: ...`。

---

## 4. 元数据表（H1 之下，reST `csv-table`）

固定 8 字段，按顺序。下面是**截图里的真实写法**（reST `.. csv-table::` + `:widths:`）：

```rst
.. csv-table::
   :widths: 7, 40

   "Features Ref.:", "| cOAM - 5GC000399, 5GC001543-MA, 5GC002344-Q, LTE5355-A
   | vDUOAM - 5GC001662-F, CB005792-V-A, CB008964-CR-A-B1"
   "Req Ref.:", "| cOAM - 11426438, 11781983, 11426689, 11426342
   | vDUOAM - 11804488, 11804491, 11426948"
   "Prontos:", "PR794390"
   "Hw unit:", "cOAM - Generic, vDUOAM - Generic"
   "PIT testable:", "Yes"
   "Responsible EFS FC:", "FC_EFS_FRONTHAUL"
   "Document Owner(s):", "| cOAM - I_MN_RAN_RD_BOAM_AS_EFS_FH_RUMGMT@internal.nsn.com
   | vDUOAM - I_MN_RAN_RD_BOAM_AS_EFS_FH_RUMGMT@internal.nsn.com"
   "Deployment:", "cOAM, vDUOAM"
```

| Field | 填什么 | 找不到时 |
| --- | --- | --- |
| **Features Ref.** | 需求库 Feature / Sub-feature 编号（多个用 `\|` 换行） | 写 `feature-0000`（占位，**评审前必替换**） |
| **Req Ref.** | 关联需求编号 | 同占位规则 |
| **Prontos** | Pronto / 变更单号 | 无则 `N/A` |
| **Hw unit** | 适用硬件单元（如 `cOAM - Generic`） | `N/A` |
| **PIT testable** | `Yes` / `Partial` / `No` + 可验证依据 | 不可测写替代验证 |
| **Responsible EFS FC** | 责任功能簇（如 `FC_EFS_FRONTHAUL`） | 责任团队 |
| **Document Owner(s)** | **可达邮箱 / 组** | 不能只写人名 |
| **Deployment** | 部署形态（如 `cOAM, vDUOAM`） | 部署目标 |

> 本仓库项目级 HLD 表头的 **`Feature ref`** 与本表的 **`Features Ref.`** 是同一概念（对接需求库），
> 两者通过 Feature 编号串联，缺了不可追溯。

> **MyST 备选**（写 `.md` 时）：用普通两列表 `| Field | Value |` 代替 `.. csv-table::`；
> 多值换行用 `<br/>` 或继续表格行。

---

## 5. 九个分区：必填判定 + 每节内容写法（reST 原生）

> 全部用 `**加粗伪标题**`，**不是** `##`。这是 BOAM 的真实写法（见截图）。

### 5.1 Purpose（必填）
一句话说明这个用例做什么。例：`To delete the carriers on the radio module.`
不要写元描述（"本用例描述…"），直接给设计结论。

### 5.2 Actors（必填）
参与者清单，逗号分隔，主 actor 在前。例：`OAM, RU/RU_Proxy`。
与项目级 HLD 的「参与者与职责」不同：此处**只列名字**，职责在时序图与异常里体现。

### 5.3 Preconditions（必填）
触发前必须满足的状态，逐条 `-` 列。可引用其他用例：`- The carriers are not activated on the radio (:ref:\`coam:RMgmt_CarrierDeletion\`).`
无前置则写 `N/A`（但保留伪标题）。

### 5.4 Triggers（必填）
触发来源，逐条 `-` 列。两种写法：
- 外部事件：`- Cell recalculation is triggered and need clear deactivated carriers.`
- 被别的用例调用：`- 1 :ref:\`coam:RMgmt_CarrierDeletion\` (...)`.

### 5.5 Description（必填，核心）
**内嵌 PlantUML 时序图**（见 §6），用 reST 的 `.. uml::` 指令（截图里的真实写法）：

```rst
**Description:**

.. uml::

   @startuml
   participant OAM
   participant RU as "RU/RU_Proxy"
   ...
   @enduml
```

图前最多一句引导语（如 `The sequence diagram below covers the normal deletion flow and its exception branches.`），
绝不列清单复述要求。图后若有必要补充说明，紧跟图写。

### 5.6 Post conditions（必填）
一句话终态，**必须覆盖成功与失败两条路**。例：
`The radios' carriers are deleted and related resource on radio side is cleared.`
（失败路径的终态在 Exceptions 里描述；此处写主成功态即可，但不得暗示"一定成功"。）

### 5.7 Exceptions（必填）
异常清单，必含 **`Exc all:`** 通用异常（任何步骤都可能发生的，如超时、被调方返回错误），再列特定异常。
每条三要素：**触发条件 + 返回值 / 状态 + 上报告警（fault 号 + 含义）**。例（截图真实内容）：

```rst
**Exceptions:**

Exc all: Upon any R1 SOAP response timeout for 60s, OAM raises :ref:`NMgmtRP1_Fault1806EFaultIdCommunicationFailure` with \
   faultyObject 'MRBTS/EQM_R/APEQM_R/RMOD_R' or 'MRBTS/EQM_R/APEQM_R/ASIRMOD_R', faultState 'start', faultSubCaseId '2', faultSeverity 'Critical'
Exc all: Upon any R1 SOAP response <responsestatus>!="OK", OAM raises :ref:`NMgmtRP1_Fault1906EFaultIdDrConfiguringFailed` with faultSubCaseId '6', faultyObject 'MRBTS/EQM_R/APEQM_R/RMOD_R' or 'MRBTS...'
```

告警号以产品《告警手册》为准；编号占位可以，假装有不行。

### 5.8 Notes and Issues（标准必含）
`[Note n]` 编号注释，逐条说明设计约束、特殊规则、待决项。例（截图真实内容）：

```rst
**Notes and Issues:**

[Note 1] If BTS role in RF sharing is secondary and not ASIR-sHUB, distName shall be prefixed with 'S-'.
[Note 4] Message type 5 is supported means:
         1. feature flag MRBTS/NR/MLENT-1/FEATCADM-1/actEcpriDelayMeasurement = true
         2. Radio supports Message type 5 in SupportedFeature, refer to :ref:`NMgmtRp1Ecpri_MSG5SessionCreation` [Note 1]
```

编号跨用例连续引用时保持全局唯一，便于他页 `:ref:` 指向。

### 5.9 References（必填）
关联用例 / 模块 / 故障定义的链接列表。诺基亚原版混用 `:ref:`（跨页锚点）与 `:com:`（组件 / 公共引用）：

```rst
**References:**

- :ref:`RMgmtRP1_Fault8006FaultIdCommunicationFailure`
- :ref:`RMgmtRp1Ecpri_CarrierDeactivation`
- :com:`CellMgmt_5gCellDeletion`
- :ref:`RMgmtRp1Ecpri_CarrierActivation`
- :ref:`RMgmtRp1Ecpri_BeamformingCalibrationWindowConfiguration`
```

无关联则写 `N/A`（但保留伪标题）。

> **MyST 备选**（写 `.md` 时）：把各分区改成真标题 `## Purpose` 等（进 TOC）；
> 跨页引用改用 Markdown 相对链接 `[名](other_page.md)`，**禁用** `:doc:`/`{doc}`/`{ref}`；
> `:com:` 改为普通链接或相对链接。

---

## 6. 正文 UML 怎么画（PlantUML 时序图 · reST `.. uml::`）

用例级 HLD 的图**只用时序图**（参数定义不在本层，已上移到项目级 / 接口文档）。

### 6.1 两种嵌入方式
- **reST 原生（截图真实写法）**：页内 `.. uml::` 指令，由 `sphinxcontrib.plantuml` 在构建期渲染：
  ```rst
  .. uml::

     @startuml
     participant OAM
     ...
     @enduml
  ```
- **预渲染 SVG（MyST / 离线友好）**：源码 `<模块目录>/uml/<uc_id>.puml` → `python scripts/render_uml.py` →
  `docs/_static/uml/<uc_id>.svg` → 页面 `.. image:: ../../_static/uml/<uc_id>.svg`（或 MyST `![alt](../../_static/uml/<uc_id>.svg)`）。
  本仓库 HLD 图示默认走**预渲染 SVG**（图与站点构建解耦，离线 / CI 可复现）。

### 6.2 时序图硬规则（来自诺基亚范本）
- **participant 用别名显式命名**：`participant OAM as "OAM/vDUOAM"`、`participant RU as "RU/RU_Proxy"`。
- **输入变量用 `note over` 框声明**：`note over OAM` … `**Input:** <channelsToBeDeleted>` … `end note`。
- **迭代用 `loop`**：`loop for each RMOD in <RMOD_LIST>` … `end`（框内注释写明并行/串行语义）。
- **条件分支用 `opt`**：`opt [<condition>]` … `end`；可嵌套。
- **跨用例 / 跨模块引用用 `ref` 框**（BOAM 签名写法）：
  `ref over OAM, RU: [[#rmgmt_carrier_deletion MOD: Carrier Deletion]]`——
  框内 `[[#anchor]]` 在源站是锚点；本仓库改为 `:ref:` 或描述文字 + 见 References。
- **消息箭头**：请求 `OAM -> RU: <rp1> modifyParameterReq (managedObject == <x>)`；
  响应 `OAM <-- RU: <rp1> parValueChangeInd (managedObject == <x>, status == <new status>)`。
  参数用逗号 / 括号列举，`\n` 折行（PlantUML 用 `\n`）。
- **告警用 `note over` 红底框**：`note over OAM #FFD5D5 : raise fault 1806 - RU not responding`。
- **版本标记**：诺基亚原版首行 `'use faust 1.1`（内部工具标记），本仓库可删或改成 `' v1.0。

### 6.3 范本级 puml（适配本仓库写法）

```plantuml
@startuml rmgmt_carrier_deletion
' v1.0 — eCPRI RP1 Radio Carrier Deletion

participant OAM as "OAM/vDUOAM"
participant RU as "RU/RU_Proxy"

note over OAM
  **Input:** <cell> == <<cell to be deleted>>
  <RMOD_LIST> == <<all the RMODs of the <cell>>>
  Execute the deletion by each RMOD in <RMOD_LIST> in parallel.
end note

loop for each RMOD in <RMOD_LIST> (handled in parallel)
  note over OAM: <channels> == <<All the channels of <cell> of <RMOD>>>
  ref over OAM, RU: [Resources Serving Cell Deletion](rmgmt_resources_serving_cell_deletion.md)
  ref over OAM, RU: [Cancel Faults](rmgmt_cancel_faults.md)
  ref over OAM, RU
    **Input:** <channelsToBeDeleted> == <channels>
    [Beamforming Calibration Window Deletion](rmgmt_beamforming_calibration_window_deletion.md)
  end ref
  opt [Message type 5 not supported and <actECPRItransportForORANAndTSN> exists]
    ref over OAM, RU
      **Input:** <channelsToBeDeleted> == <channels>
      [Transport Configuration Deletion](rmgmt_transport_configuration_deletion.md)
    end ref
  end
end

note over OAM #FFD5D5 : Exc all — R1 timeout 60s -> raise fault 1806 - Communication Failure
note over OAM #FFD5D5 : Exc all — response != OK -> raise fault 1900 - Dr Configuring Failed
@enduml
```

---

## 7. 可复用提示词（直接喂给 AI · reST 原生版）

````text
你是写高层级设计（HLD）的文档工程师。按「用例级 / 模块级 HLD（诺基亚 BOAM 风，reST 原生）」规范，
为下面的用例 / 模块写一页设计文档（reStructuredText，构建于 Sphinx）。

【语言要求】
- 页面正文全部用英文（读者是 SW / RAN 工程师）：标题、章节名、表格、异常、图内文本一律英文。
- 参数名 / 枚举值 / 错误码 / 故障号保持英文原名，不翻译。
- 简单现在时、主动语态，一句说一件事。

【不要写进页面的内容（公共声明，统一在规范里声明，不占篇幅）】
- 不写"本图展示了一次…""下面这张图说明…"等元描述；要求转化成图上的分支、表里的行、正文结论。
- 不写"这是样例 / 编号是占位 / 告警号以手册为准"的 note；占位编号可以，假装有不行。
- 页面只写该用例的可验证技术内容。

【用例信息】
- 类型与标题：UC: <用例名> 或 MOD0: <模块名>
- UC / MOD ID（锚点）：<如 RMgmtRp1EcprI_CarrierDeletion>
- Features Ref.：<需求库 Feature 编号，没有写 feature-0000>
- Req Ref.：<关联需求编号>
- Prontos / Hw unit / Responsible EFS FC / Deployment：<给出>
- Document Owner 邮箱：<可达邮箱 / 组>
- PIT testable：Yes/Partial/No + 可验证依据
- Actors：<参与者清单>
- Preconditions：<前置条件，逐条>
- Triggers：<触发条件，逐条；被他用例触发写 :ref:>
- 异常场景：<逐条：触发条件 / 返回值或状态 / 上报告警 fault 号与含义>
- 跨用例引用：<本用例时序图里要 ref 到哪些其他用例/模块，给目标锚点>
- Notes：<设计约束 / 特殊规则 / 待决项>

【强制结构，顺序不可变】
1. 文件首行隐式锚点：`.. _<UC_ID>:`
2. 一级标题 = `UC: <名>` 或 `MOD0: <名>`（`===` 下划线），符号名用双反引号
3. 元数据表 `.. csv-table::`（:widths: 7, 40），固定 8 字段：
   Features Ref. / Req Ref. / Prontos / Hw unit / PIT testable /
   Responsible EFS FC / Document Owner(s) / Deployment
4. **Purpose:** （粗体伪标题，非 ##）→ 一句话
5. **Actors:** → 参与者清单
6. **Preconditions:** → 逐条，无则 N/A
7. **Triggers:** → 逐条，被他用例触发写 :ref:，无则 N/A
8. **Description:** → 一句引导语 + `.. uml::` 内嵌 PlantUML 时序图
   （参与者用别名；输入用 note over；迭代用 loop；条件用 opt；跨用例用 ref 框；
    告警用红底 note over 写 raise fault <号> - <含义>）
9. **Post conditions:** → 一句话终态
10. **Exceptions:** → 必含 `Exc all:` 通用异常（超时 / 被调方错误 → 对应 fault），再列特定异常
11. **Notes and Issues:** → `[Note n]` 编号注释
12. **References:** → `:ref:` / `:com:` 列出关联用例 / 模块 / 故障定义，无则 N/A

【Sphinx 索引】
- 跨页引用用 :doc:（整页）或 :ref:（带锚点节）；段内锚点用 `.. _target:`。
- 新页必须在父级 toctree 登记，否则不进导航、不被构建。
- 分区用 **加粗伪标题**（`**Purpose:**`），不进 TOC；若想进 TOC 改用 `## Purpose`。

【图】
- 写法一（reST 原生）：`.. uml::` 指令 + sphinxcontrib.plantuml 构建期渲染。
- 写法二（预渲染离线友好）：源码 <模块目录>/uml/<uc_id>.puml → python scripts/render_uml.py →
  docs/_static/uml/<uc_id>.svg → `.. image:: ../../_static/uml/<uc_id>.svg`。
- 图内文本英文；如需中文界面可加 skinparam defaultFontName，但 BOAM 用例图默认英文。
````

> **MyST 备选提示词差异**：把上述结构里的 `.. _Anchor:` / `===` / `.. csv-table::` / `**Purpose:**` /
> `.. uml::` / `:ref:` 分别替换为 `#` / `##` / 管道表 / `## Purpose` / `![alt](...svg)` / Markdown 相对链接，
> 并**禁用** `:doc:`/`{doc}`/`{ref}`。

---

## 8. 与项目级 / Release 级 HLD 的衔接

| 维度 | 用例 / 模块级（本规范 · reST） | 项目 / Epic 级 | Release 级 |
| --- | --- | --- | --- |
| 粒度 | 单个 UC / MOD | 一条 HL | 整栈分层 |
| 标题前缀 | `UC:` / `MOD0:` | HL 名称 | — |
| 读者 | SW / RAN 工程师 | 多部门干系人 | 架构师 |
| 正文语言 | 英文 | 中文 | 英文 |
| 分区写法 | `**加粗伪标题**`（不进 TOC） | `##` 真标题 | `##` 真标题 |
| 表头 | Features Ref. / Req Ref. | Feature ref | — |
| 图 | 时序图（消息流 + 异常） | 组件图（总体）+ 时序图 | 分层架构图 |
| 核心产出 | 单用例消息怎么走、报什么警、引哪个模块 | 谁做什么、用什么工具 | 分层与层间契约 |

三层通过 **Feature ref / Req Ref / LL 编号** 串联：Release 级定分层 → 项目级把 HL 拆 LL →
用例级把某个 LL / Feature 落成单个可测 UC。
