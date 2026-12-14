# Lab Report Writer (`lab-report-writer`)

一个面向理工科本科与研究生课程实验报告（`.docx`）的 **AI Agent Skill**，兼容 **Antigravity / T3 Code / Codex / Claude Code** 等支持 `SKILL.md` 规范的 Agent 平台。

它将真实工程实验报告写作中高频踩坑的规范沉淀为端到端闭环：**自动归类材料 → 严格按模板建构与讲义逻辑推进 → 定量/定性分流 → Word 原生 `oMath` 公式与统一字体排版 → 自动红线审计 + 逐页视觉 QA → 零过程文件残留交付**。

---

## 核心特性

- **零手动分拣的 5 目录工作流**：Agent 自动将任务材料归类至 `1_模板/`、`2_讲义/`、`3_实验数据/`、`4_参考资料/`，最终成品单独输出至 `输出/`，质检完成后自动清空全部临时脚本、PDF 与渲染截图。
- **第一页封面默认不处理**：保护模板或作者原有封面信息，不擅自填写或篡改日期、地点等字段。
- **模板结构 × 讲义逻辑双约束**：严格遵循课程模板一级章节与原有外框表结构（严禁擅自加嵌套表）；数据处理顺序严格顺着讲义推进，且彻底去除「对应讲义/教程 XXX」等 AI 元话语。
- **定量与定性精准分流**：
  - 实测数据计算型实验（光电子学、半导体物理、模电、电路分析等）：完整输出公式、真实数值代入、计算结果与规范单位。
  - 仿真波形/云图型实验（Cadence、HSPICE、COMSOL 等）：以定性机理分析为主，严禁对着截图硬读编数。
- **出版级统一排版与原生公式**：黑体/宋体 + Times New Roman + Consolas 唯一字号标准，全部数学公式采用 Word 原生可编辑 `oMath`，网表/代码采用上方独立注释行，图题简洁无括号多余解释。
- **自动化红线审计脚本**：内置 `scripts/audit_docx.py`，在渲染 QA 前自动拦截元话语、括号解释图题、裸 Unicode 上下标与异常嵌套表。

---

## 目录结构

```text
lab-report-writer/
├── SKILL.md                       # 核心技能指令（5 步闭环 + 写作与排版红线 + 自检清单）
├── README.md                      # 开源说明文档
├── references/
│   ├── subject-guides.md          # 9 大理工科方向分科目写作与数据处理指南（按需加载）
│   └── typography-and-qa.md       # 统一字体表、Word 模板脏元素清理与 Windows 渲染 QA 细则
└── scripts/
    └── audit_docx.py              # 可独立运行的 .docx 红线自动审计脚本
```

---

## 安装与使用

### 1. 安装 Skill
将 `lab-report-writer/` 文件夹复制到对应平台的 skills 目录即可自动发现：

- **项目级（推荐）**：`<your-workspace>/.agents/skills/lab-report-writer/`
- **Antigravity / Gemini 全局**：`~/.gemini/config/skills/lab-report-writer/` 或 `~/.agents/skills/lab-report-writer/`
- **Codex 全局**：`~/.codex/skills/lab-report-writer/`

### 2. 调用方式
在对话中直接点名技能并给出实验材料目录：
```text
$lab-report-writer 完成 <你的实验目录路径>
```
或直接用自然语言说明“使用 `lab-report-writer` 撰写/修订这份实验报告”。

### 3. 单独运行红线审计脚本
需要依赖 `python-docx`：
```bash
pip install python-docx
python scripts/audit_docx.py path/to/your_report.docx
```

---

## License

MIT
