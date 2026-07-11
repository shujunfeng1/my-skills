---
name: email-dashboard-auto
description: >-
  邮件附件自动同步成网页数据看板的完整工作流。适用于：每天/定期收到带 Excel 附件的邮件，
  需要自动解析数据并生成可分享的网页看板。覆盖邮箱 IMAP 连接、Excel 解析、数据聚合、
  看板生成、GitHub Actions 定时触发、GitHub Pages 部署的全链路。
  触发词：邮件附件看板、自动数据看板、Excel 邮件自动化、IMAP 数据同步、定时看板更新。
agent_created: true
---

# 邮件附件自动同步成网页看板

将定期收到的带 Excel 附件的邮件，自动解析为数据看板并部署为公网可访问的网页，支持筛选、下载、定时自动更新，电脑关机也能运行。

## 适用场景

- 每天收到固定格式的 Excel 附件邮件（订单/报表/卡单/异常数据等）
- 需要将 Excel 数据可视化为看板，分享给团队成员查看
- 需要定时自动更新，不依赖人工操作
- 需要支持手机端查看

## 前置条件

- Python 3.11+（本地开发用）
- 邮箱已开启 IMAP 服务，有 IMAP 授权码
- GitHub 账号
- Excel 附件样本文件（用于字段映射分析）

## 完整工作流

### 第一步：分析 Excel 数据结构

1. 读取 Excel 样本文件，获取所有 Sheet 名称、列名、数据类型
2. 与用户确认字段映射关系：哪些列对应看板的哪些维度和指标
3. 确认取值逻辑：去重计数 / 计数 / 求和 / 直接取值
4. 确认空白值处理方式（如填充为"公海"或其他默认值）
5. 确认看板需要展示的 KPI、图表类型、筛选器、聚合表层级

### 第二步：创建项目结构

```
project-name/
├── .github/workflows/update-dashboard.yml  # GitHub Actions 工作流
├── pipeline/
│   ├── email_reader.py                      # IMAP 邮件读取
│   ├── excel_parser.py                      # Excel 解析 + 字段映射
│   ├── data_processor.py                    # 聚合计算 + JSON 生成
│   └── run_pipeline.py                      # 管道主入口
├── config/
│   └── settings.json                        # 字段映射 + 看板配置（不含凭据）
├── docs/                                     # GitHub Pages 根目录
│   ├── index.html                            # 看板页面
│   └── dashboard_data.json                   # 数据（自动生成）
├── requirements.txt
└── .gitignore
```

使用 `assets/` 目录中的模板创建以上文件，根据用户的 Excel 结构修改 `settings.json` 中的字段映射。

### 第三步：编写配置文件

编辑 `config/settings.json`，设置：
- `email.subject_filter`：邮件主题关键词
- `email.attachment_keyword`：附件文件扩展名（如 `.xlsx`）
- `excel.sheet_name`：目标 Sheet 名
- `excel.field_mapping`：Excel 列名 → 看板字段的映射
- `excel.blank_fields`：需要空白填充的字段列表
- `excel.blank_replacement`：空白填充值（如"公海"）
- `dashboard.metrics`：KPI 计算规则（column + agg 方式）
- `dashboard.grouping_fields`：聚合表分组层级
- `dashboard.filter_fields`：筛选器字段列表

详细配置说明见 `references/config-guide.md`。

### 第四步：实现数据管道

管道四个模块的职责和代码模板见 `assets/` 目录：

1. **email_reader.py**：IMAP SSL 连接 → UTF-8 中文搜索 → 下载附件
2. **excel_parser.py**：pandas 读取 Excel → 字段映射 → 空白填充 → 类型转换
3. **data_processor.py**：KPI 计算 → 图表数据 → 聚合表 → 明细数据 → JSON 输出
4. **run_pipeline.py**：串联以上三步，输出到 `docs/` 目录

### 第五步：创建看板页面

使用 `assets/dashboard.html` 模板，根据用户需求调整：
- KPI 卡片数量和标签
- 图表类型和数量
- 筛选器字段
- 聚合表和明细表的列
- 配色方案（CSS 变量）

看板设计规范见 `references/dashboard-design.md`。

### 第六步：创建 GitHub Actions 工作流

使用 `assets/update-dashboard.yml` 模板，修改：
- cron 时间（北京时间 = UTC + 8）
- Python 版本
- 依赖列表

### 第七步：部署到 GitHub

1. 安装 GitHub CLI：`winget install --id GitHub.cli` 或从 https://cli.github.com 下载
2. 登录：`gh auth login`（选择 GitHub.com → HTTPS → Web browser）
3. 创建仓库并推送代码：
   ```bash
   cd project-name
   git init
   git config user.name "用户名"
   git config user.email "邮箱"
   git branch -m main
   git add -A
   git commit -m "初始版本"
   gh repo create project-name --public --source=. --remote=origin --push
   ```
4. 设置 Secrets（邮箱凭据）：
   ```bash
   echo "imap.example.com" | gh secret set IMAP_SERVER
   echo "993" | gh secret set IMAP_PORT
   echo "user@example.com" | gh secret set EMAIL_ACCOUNT
   echo "授权码" | gh secret set EMAIL_PASSWORD
   ```
5. 启用 GitHub Pages（从 main 分支 /docs 目录）：
   ```bash
   gh api repos/用户名/项目名/pages -X POST -f "source[branch]=main" -f "source[path]=/docs"
   ```
6. 手动触发工作流验证：
   ```bash
   gh workflow run update-dashboard.yml
   gh run list --limit 3
   gh run view <run-id>
   ```

详细部署步骤见 `references/github-actions-setup.md`。

## 踩坑要点

完整踩坑记录见 `references/pitfalls.md`，关键项：

1. **IMAP 中文搜索**：必须设置 `mail._encoding = "utf-8"` + `mail.search("UTF-8", ...)`
2. **时区差异**：GitHub Actions cron 用 UTC，北京时间需 -8 转换；IMAP 日期搜索可能跨天
3. **日期搜索兜底**：今天 → 昨天 → 最近所有匹配，三层兜底确保不漏
4. **JSON 序列化**：pandas 的 NaN/Timestamp 需手动转为 Python 原生类型
5. **饼图标签重叠**：长标签改用横向柱状图，图例放底部
6. **端口占用**：Flask 开发服务器异常退出后用 PowerShell 查杀端口占用进程

## 扩展方向

- 历史趋势：引入 SQLite 存储每日数据，看板增加趋势折线图
- 多日对比：日期选择器 + 范围聚合
- 权限控制：前端密码验证
- 邮件通知：GitHub Actions 中增加发邮件步骤
- 多邮件源：email_reader 支持多个搜索条件
