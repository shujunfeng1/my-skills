# 部署指南

## GitHub Actions

### 推荐目录

```text
.github/workflows/leaderboard.yml
automation/leaderboard/leaderboard.py
automation/leaderboard/test_leaderboard.py
automation/leaderboard/README.md
```

### Secrets

至少配置：

```text
REDASH_API_KEY
WECHAT_WEBHOOK_URL
```

多查询建议独立命名：

```text
REDASH_GMV_API_KEY
REDASH_VISIT_API_KEY
```

Secret可以保存纯Key或完整API URL，但不要包含复制时附带的中文逗号、引号或Markdown括号。程序仍应做清洗。

### 时区

GitHub cron使用UTC。中国标准时间减8小时：

```text
北京时间11:00 -> UTC 03:00
北京时间15:05 -> UTC 07:05
北京时间18:05 -> UTC 10:05
```

每个时段建议写独立cron，便于映射消息中的计划时间：

```yaml
schedule:
  - cron: "0 3 * * *"
  - cron: "0 7 * * *"
  - cron: "0 10 * * *"
```

不要用Runner实际启动分钟替代业务时段。任务排队时仍显示计划时段；若延迟超过可接受窗口则拒绝推送。

### 上线顺序

1. 本地单元测试；
2. 本地真实Redash dry-run；
3. 推送分支并创建PR；
4. 配置Secrets；
5. 合并到默认分支；
6. 云端`dry_run=true`；
7. 云端`dry_run=false`正式推送；
8. 检查下一次定时计划。

定时workflow只有位于默认分支时才按schedule运行。

## Windows本地任务

### 凭证

优先使用用户级环境变量或权限受限的`.env`。禁止把真实Key写入脚本。

示例启动脚本见`assets/local-task-template.ps1`。

### 任务计划程序

- 程序：`powershell.exe`
- 参数：`-NoProfile -ExecutionPolicy Bypass -File C:\path\run_leaderboard.ps1`
- 起始位置：项目目录
- 勾选“错过计划后尽快运行”前，先确认业务是否允许错时播报
- 设置失败重试，但避免同一时段并发运行
- 记录标准输出和错误日志

### 风险

- 睡眠、关机、断网、VPN失效都会导致漏跑；
- 本地系统时间和时区必须正确；
- 用户密码变更、电脑更换时需要迁移任务；
- 定期检查任务计划历史和日志。

## 企业微信Webhook

使用Markdown消息：

```json
{
  "msgtype": "markdown",
  "markdown": {"content": "..."}
}
```

成功响应：

```json
{"errcode": 0, "errmsg": "ok"}
```

先dry-run生成预览，再发带“联调测试”标记的真实消息。确认后去除测试标记。
