---
name: redash-leaderboard-automation
description: 通过逐步问询设计、开发、验证并部署由 Redash 数据驱动的红黑榜、排行榜和企业微信定时播报。用于用户提出制作销售/拜访/转化/业绩红黑榜，配置 Top/Bottom 排名、人均或转化率、挂0与新人规则，通过 Redash API 取数，并选择 GitHub Actions 云端部署或本地电脑定时运行的场景。
---

# Redash 红黑榜自动化

把模糊的红黑榜需求转化为经过口径确认、真实数据验证、凭证安全且可稳定定时运行的项目。

## 必须遵循的工作方式

1. **分阶段问询，不要一次抛出完整问卷。** 每轮只问当前阶段最关键的 1–3 个问题，等待用户回答后再进入下一轮。
2. 用户已提供的信息不要重复询问；维护一份“已确认 / 待确认”清单。
3. 在用户确认《需求与口径确认表》前，不要声称指标口径已定稿。
4. 在真实 Redash 数据、Webhook、定时任务均验证前，不要声称已上线。
5. 凭证只能通过环境变量、GitHub Secrets 或受控本地配置注入。发现 Key/Webhook 被粘贴到聊天、代码或日志时，完成测试后提醒轮换。
6. 原始人员、客户或订单明细只在临时运行环境处理；日志和仓库只保留必要的聚合校验结果。

详细问题清单见 [references/intake-questionnaire.md](references/intake-questionnaire.md)。

## 阶段一：确认部署方式

先问用户选择：

- **GitHub Actions 云端运行（优先推荐）**
- **本地电脑定时运行**

向用户说明：

| 方式 | 优点 | 缺点 | 适用情况 |
|---|---|---|---|
| GitHub Actions | 不依赖个人电脑；日志、版本、Secrets、回滚清晰；适合多人维护 | 需要 GitHub 账号和私有仓库；cron 使用 UTC；任务可能排队延迟 | 有 GitHub 条件、要求稳定长期运行 |
| 本地电脑 | 无需 GitHub；可以直接使用内网和本机登录状态；配置直观 | 必须保持电脑开机联网；凭证和日志在本机；维护、审计、交接较弱 | 无 GitHub 账号、Redash 仅内网可访问、短期试用 |

同时确认：

1. 操作系统与时区；默认中国业务使用 `Asia/Shanghai`。
2. 是否每天运行，还是仅工作日。
3. 是否允许云端 Runner 访问 Redash 与企业微信 Webhook。

若 Redash 仅能在公司内网访问，优先选择本地任务，或使用具备网络访问能力的自托管 Runner；不要假设 GitHub 托管 Runner 能访问内网。

## 阶段二：确认 Redash 数据契约

逐步收集：

1. Redash 基础地址、查询 ID 或查询链接。
2. SQL、查询结果字段截图或脱敏样例。
3. 参数名、参数类型、日期格式和默认值。
4. API Key 类型：查询级 Key 或用户级 Key；未知时使用 `auto` 鉴权。
5. 一行数据的业务粒度和唯一键，例如“一名 BD 一行，唯一键为 `oa_id`”。
6. 必需字段：在职状态、入职日期、排名维度、主指标、挂0字段。

### 判断是否需要新建 API 专用查询

出现以下任一情况时，建议复制成独立查询：

- 依赖仪表盘顶部参数映射；
- 使用查询型下拉、多选或动态日期参数；
- API 需要同时传多个可推导的日期参数；
- 查询只返回有业绩/有行为人员，无法识别挂0人员；
- 查询结果不是一人一行或唯一键不稳定；
- 查询返回大量与榜单无关的敏感字段；
- 浏览器能运行，但 API Key 无法独立执行。

API 专用查询优先改造成：

- 一个普通文本日期参数 `api_date=YYYY-MM-DD`；
- 固定或明确可传的业务范围；
- 以在职人员表为主表，`LEFT JOIN` 指标，确保0值人员仍返回；
- 一人一行，包含唯一键、入职日期、维度和原始数值字段；
- 比率字段保留分子和分母，不只输出格式化的百分号字符串。

详细规则见 [references/redash-query-contract.md](references/redash-query-contract.md)。

## 阶段三：验证 Redash API

参数化查询必须使用：

```http
POST /api/queries/{query_id}/results
Content-Type: application/json; charset=utf-8
```

```json
{
  "parameters": {"api_date": "2026-08-10"},
  "max_age": 0
}
```

不要依赖不带参数的 `GET .../results.json`；它常返回“没有缓存结果”。

优先运行本 Skill 自带脚本：

```powershell
$env:REDASH_API_KEY = '<secret>'
python scripts/redash_api_query.py `
  --base-url 'https://redash.example.com' `
  --query-id 12345 `
  --auth-mode query-param `
  --max-age 0 `
  --param 'api_date=2026-08-10' `
  --output result.json
```

若是用户级 Key，使用：

```powershell
--auth-mode header
```

若类型未知，先分别验证查询参数和请求头方式，最终项目可使用 `auto`。

验证至少包括：

- `success=true`；
- 行数、字段数和 `retrieved_at`；
- 唯一键重复数；
- 必需字段缺失数；
- 每个关键分组的行数；
- 当前业务范围是否完整；
- 强制刷新后没有误取旧缓存。

## 阶段四：确认榜单设计

先确认需要几个榜单，再逐个确认：

1. 榜单名称和推送标题。
2. 主指标和排序方向。
3. 排名维度，例如省区、团队、人员。
4. 每个维度的 Top N、Bottom N。
5. 排名行需要展示的辅助指标。
6. 每个榜单的推送时间。

### 指标类型

- **人均**：`所有纳入口径的指标总额 / 有效人数`。
- **加权转化率**：`分子合计 / 分母合计`；不要平均个人百分比。
- **总量**：直接按分组求和。
- **平均值**：仅当业务明确要求平均记录值时使用。

对并列名次设置稳定排序，例如：

- 红榜：主指标降序 → 辅助指标降序 → 名称升序；
- 黑榜：主指标升序 → 辅助指标升序 → 名称升序。

若实体数过少导致红黑榜重叠，应提前约定：减少名次、允许重叠或跳过该维度。

详细公式和异常处理见 [references/metric-rules.md](references/metric-rules.md)。

## 阶段五：确认特殊规则

必须逐项确认：

- 是否只看在职人员；在职字段或 SQL 条件是什么；
- 新人保护天数，边界是 `< N` 还是 `<= N`；
- 新人指标是否进入分子；是否进入人均分母；是否进入挂0；
- 挂0定义：`=0`、`<=0`、空值是否视为0；
- 比率的最小样本阈值；样本不足是否不排名；
- 排除人员、团队、省区或测试账号；
- 缺失入职日期、空团队、重复唯一键如何处理；
- 是否需要特殊预警，例如连续挂0、低于阈值、异常波动；
- 失败后重试、重复推送和错时推送如何处理。

默认建议仅用于推动讨论，不得冒充已确认口径：

- 在职人员才进入榜单；
- 入职未满7天：指标进入分子，不进入人均分母，不进入挂0；
- 空数值按0处理，缺失维度显示“未分组”；
- 缺失入职日期先计入人数并单独告警；
- 转化率使用加权口径；
- 定时延迟超过90分钟时拒绝推送。

## 阶段六：输出确认表

在开发前向用户展示并确认：

```text
部署：GitHub Actions / 本地任务
时区与运行日：
Redash查询与日期参数：
人员唯一键与在职口径：
数据范围：
榜单1：名称 / 主指标 / 维度 / Top-Bottom / 展示字段
榜单2：...
新人规则：
挂0规则：
特别预警：
推送时间：
Webhook：通过哪个环境变量配置
验收标准：
```

可将确认内容保存为 `leaderboard-requirements.json`，结构参考 [assets/leaderboard-requirements.example.json](assets/leaderboard-requirements.example.json)。

运行配置校验：

```powershell
python scripts/validate_requirements.py leaderboard-requirements.json
```

## 阶段七：实现项目

### GitHub Actions

至少创建：

```text
project/
├── .github/workflows/<leaderboard>.yml
├── automation/<leaderboard>/leaderboard.py
├── automation/<leaderboard>/test_leaderboard.py
├── automation/<leaderboard>/README.md
└── .gitignore
```

必须包含：

- `workflow_dispatch` dry-run；
- 分开的 UTC cron，便于映射计划时段；
- `concurrency` 防止重叠；
- 计划时段与北京时间的显式映射；
- 可接受延迟窗口；
- Secrets存在性检查；
- 单元测试；
- 输出目录使用 `$RUNNER_TEMP`；
- 不上传原始数据 Artifact。

参考 [assets/github-actions-template.yml](assets/github-actions-template.yml) 和 [references/deployment-guide.md](references/deployment-guide.md)。

### 本地电脑

至少创建：

```text
project/
├── leaderboard.py
├── run_leaderboard.ps1
├── .env.example
├── logs/
└── README.md
```

使用 Windows任务计划程序或系统 cron。必须说明：

- 电脑需在时段内开机联网；
- 真实凭证放在受限环境变量或本机 `.env`，并将 `.env` 加入忽略；
- 设置任务失败重试和日志保留；
- 避免同一时段重复运行；
- 首次先 dry-run，再执行真实 Webhook。

参考 [assets/local-task-template.ps1](assets/local-task-template.ps1)。

## 阶段八：测试与验收

按顺序执行：

1. 静态检查和单元测试。
2. 使用真实 Redash 数据 dry-run。
3. 核对总行数、唯一人员数、关键分组人数。
4. 人工回算至少一个红榜分组和一个黑榜分组。
5. 检查新人、挂0、空值、分母为0、并列名次。
6. 真实 Webhook推送一次并检查排版与长度。
7. 云端或本地调度器手动运行一次。
8. 验证下一计划时段和时区。
9. 扫描代码、Git差异和日志，确保没有Key、Webhook和原始明细。

完整清单见 [references/acceptance-checklist.md](references/acceptance-checklist.md)。

## 交付要求

最终必须明确报告：

- 已确认的业务口径；
- 项目文件和部署位置；
- Secrets或本地环境变量名称；
- 测试数据时间、行数、字段数和质量检查；
- dry-run与正式推送结果；
- 定时时间的业务时区与UTC换算；
- 尚未完成或需要用户操作的事项；
- 凭证是否需要轮换。
