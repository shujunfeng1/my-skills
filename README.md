# My Skills

个人技能库 — 可复用的Skills(任意AI工具皆可用，以下以workbuddy为例) 集合。

每个 Skill 是一个独立的目录，包含完整的用法说明、使用场景、代码模板和参考文档。

## Skills 列表

| Skill | 说明 | 触发场景 |
|-------|------|---------|
| [email-dashboard-auto](./email-dashboard-auto/) | 邮件附件自动同步成网页数据看板 | 每天收到带 Excel 附件的邮件，需要自动生成可视化看板并部署到网页 |
| [business-case-long-poster](./business-case-long-poster/) | 将销售、运营与成交复盘案例整理为统一风格的 HTML 长图海报 | 制作内部案例分享、实战复盘、培训物料或沉淀可复制打法 |
| [redash-api-query](./redash-api-query/) | 通过 Redash API 执行参数化查询并导出 JSON、CSV 或 XLSX | 自动查询 Redash 报表、处理异步任务、缓存结果与批量数据下载 |
| [redash-leaderboard-automation](./redash-leaderboard-automation/) | 通过分步问询完成Redash取数、红黑榜口径设计、企业微信播报与GitHub/本地部署 | 制作销售、拜访、转化率等Top/Bottom红黑榜并定时推送 |

## 使用方式

### 方式一：复制到 WorkBuddy Skills 目录

将需要的 Skill 目录复制到 `~/.workbuddy/skills/`：

```bash
cp -r email-dashboard-auto ~/.workbuddy/skills/
```

WorkBuddy 会自动识别并在匹配场景下触发。

### 方式二：直接参考代码模板

每个 Skill 的 `assets/` 目录包含可直接复用的代码模板，`references/` 目录包含详细配置和部署指南。

## 新增 Skill

1. 在仓库根目录创建新的 Skill 目录
2. 包含 `SKILL.md`（必需，含 YAML frontmatter）
3. 可选包含 `references/`（参考文档）和 `assets/`（代码模板）
4. 更新本 README 的 Skills 列表
5. 提交并推送

## 目录结构

```
my-skills/
├── README.md                          # 本文件
├── email-dashboard-auto/              # Skill: 邮件看板自动化
│   ├── SKILL.md                       # 用法说明 + 使用场景 + 工作流
│   ├── references/                    # 配置、部署与踩坑记录
│   └── assets/                        # Python、HTML 与工作流模板
├── business-case-long-poster/         # Skill: 业务案例分享长图
│   ├── SKILL.md                       # 核心工作流与交付要求
│   ├── agents/                        # 可选的 Agent 产品适配层
│   ├── references/                    # 内容、设计与跨工具规范
│   ├── assets/                        # 自包含 HTML 长图模板
│   └── scripts/                       # HTML 结构与编码校验脚本
├── redash-api-query/                  # Skill: Redash API 查询
│   ├── SKILL.md                       # API 规则、执行流程与安全边界
│   ├── agents/                        # 可选的 Agent 产品适配层
│   ├── references/                    # API 路径、认证与排错手册
│   └── scripts/                       # 通用查询与多格式导出脚本
└── redash-leaderboard-automation/     # Skill: Redash leaderboard automation
    ├── SKILL.md                       # Guided intake, build, validation and delivery
    ├── agents/                        # Agent interface metadata
    ├── references/                    # Intake, metrics, API, deployment and QA
    ├── scripts/                       # Redash executor and requirements validator
    └── assets/                        # Requirements, workflow, local task and message templates
```
