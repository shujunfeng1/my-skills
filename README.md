# My Skills

个人技能库 — 可复用的Skills(任意AI工具皆可用，以下以workbuddy为例) 集合。

每个 Skill 是一个独立的目录，包含完整的用法说明、使用场景、代码模板和参考文档。

## Skills 列表

| Skill | 说明 | 触发场景 |
|-------|------|---------|
| [email-dashboard-auto](./email-dashboard-auto/) | 邮件附件自动同步成网页数据看板 | 每天收到带 Excel 附件的邮件，需要自动生成可视化看板并部署到网页 |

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
└── email-dashboard-auto/              # Skill: 邮件看板自动化
    ├── SKILL.md                       # 用法说明 + 使用场景 + 工作流
    ├── references/                    # 参考文档
    │   ├── config-guide.md            # 配置文件指南
    │   ├── github-actions-setup.md    # GitHub 部署指南
    │   └── pitfalls.md                # 踩坑记录
    └── assets/                        # 代码模板
        ├── email_reader.py            # IMAP 邮件读取
        ├── excel_parser.py            # Excel 解析
        ├── data_processor.py          # 数据聚合
        ├── run_pipeline.py            # 管道入口
        ├── settings.json              # 配置模板
        ├── dashboard.html             # 看板页面模板
        ├── update-dashboard.yml       # GitHub Actions 工作流模板
        └── requirements.txt           # Python 依赖
```
