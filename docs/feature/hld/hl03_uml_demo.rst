.. _HL03_uml_routes:

HL-03 图示：两条渲染路线对照（A 预渲染可移植 SVG / B 构建期 ``.. uml::``）
=================================================================================

本页对照 HLD 时序图的两种渲染路线，并说明本项目实际采用哪一条、为什么。

下方图示为 HL-03 评审发布流水线的时序图（与 :doc:`hl03_pipeline` 同一张图）：

.. image:: ../../_static/uml/hl03_pipeline.svg
   :alt: HL-03 Docs-as-Code 评审发布流水线：PR → CI 门禁 → 三方评审 → 合并 → 自动发布，含回滚
   :align: center

A 路线（预渲染可移植 SVG，本项目采用）
----------------------------------------------------------------------
- 源文件 ``docs/feature/hld/uml/*.puml``，由 ``scripts/render_uml.py`` 在**本地（装有中文字体的机器）**
  经 ``plantuml -charset UTF-8 -tsvg`` 渲染为 SVG 并提交入库。
- 为解决「查看环境无中文字体导致方块」的问题，再用 ``scripts/embed_uml_font.py`` 把用到的
  中文字形**子集化并以内联 ``@font-face`` 嵌入 SVG**，使图彻底不依赖任何系统字体——
  GitHub、任意浏览器、CI 构建产物都能正确显示，且仍是可缩放 SVG。
- 站点构建期**零 JVM、零依赖**：``sphinx-build`` 只拷贝这些 SVG。
- 页面里再用 ``plantuml`` 围栏代码块贴出 ``.puml`` 源码（仅作可读参考，不被渲染）。

B 路线（构建期 ``.. uml::``，本项目不采用）
----------------------------------------------------------------------
- 在 HLD 页用 reST ``.. uml::`` 内嵌 UML 源码，由 ``sphinxcontrib.plantuml`` 在**构建期**
  （``plantuml -pipe``）渲染出图。
- 代价与硬约束：

  * 构建机必须装 JVM（``jdk4py``）+ ``tools/plantuml/*.jar``；
  * **关键**：PlantUML 出图依赖构建机的字体。本项目 CI 跑在 ``ubuntu-latest``，**默认无中文字体**，
    构建期渲染的中文必然变成方块——所以这条路线对中文文档在此 CI 上**不可行**；
  * 即便在本地能渲染，GitHub 源 ``.rst`` 本身也不显示图，只有构建后站点可见。

- 若日后要在本项目用 B，前提是：CI 安装中文字体（如 ``fonts-noto-cjk``）或在构建期
  对生成图做字体内嵌——成本高于 A，故本项目统一走 A。

附录：B 路线的写法示例（仅作参考，不在本仓库构建）
----------------------------------------------------------------------
.. code-block:: text

   .. uml::

      @startuml hl03_pipeline
      skinparam defaultFontName "Microsoft YaHei"
      title HL-03 Docs-as-Code 评审发布流水线
      participant "研发部" as RD
      participant "Git 仓库" as GIT
      participant "CI 门禁" as CI
      participant "三方评审" as REV
      participant "静态站" as SITE
      RD -> GIT : 提交 PR（文档变更）
      ...
      @enduml

两条路线差异小结
----------------
- **图片来源**：A 引用已入库、已内嵌字体的 ``docs/_static/uml/*.svg``；B 由 Sphinx 构建期生成（落 ``_images/``）。
- **CI 依赖**：A 构建期零依赖；B 需 JVM + 构建机中文字体。
- **可移植性**：A 的 SVG 自带子集化字体，任意环境正确显示；B 在缺字体环境（含本项目 CI）出方块。
- **GitHub 源可见性**：A 的 SVG 随仓提交，GitHub 上直接可见；B 的图只在构建后站点可见。
