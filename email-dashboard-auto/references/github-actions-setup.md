# GitHub Actions + Pages 部署指南

## 前置条件

- GitHub 账号
- GitHub CLI (gh) 已安装并登录
- 项目代码已准备好（含 pipeline/、config/、docs/ 目录）

## 安装 GitHub CLI

### Windows

```bash
winget install --id GitHub.cli
```

或从 https://cli.github.com 下载安装包。

### 登录

```bash
gh auth login
```

选择：
1. GitHub.com
2. HTTPS
3. Login with a web browser
4. 复制一次性码，在浏览器中授权

### 验证登录

```bash
gh auth status
```

## 创建仓库并推送代码

```bash
cd project-name
git init
git config user.name "你的用户名"
git config user.email "你的邮箱"
git branch -m main
git add -A
git commit -m "初始版本"
gh repo create project-name --public --source=. --remote=origin --push
```

> 注意：仓库必须为 public，GitHub Pages 在免费账号下仅支持 public 仓库。

## 设置 Secrets

```bash
echo "imap.example.com" | gh secret set IMAP_SERVER
echo "993" | gh secret set IMAP_PORT
echo "user@example.com" | gh secret set EMAIL_ACCOUNT
echo "授权码" | gh secret set EMAIL_PASSWORD
```

验证：

```bash
gh secret list
```

## 启用 GitHub Pages

```bash
gh api repos/用户名/项目名/pages -X POST \
  -f "source[branch]=main" \
  -f "source[path]=/docs"
```

Pages URL 格式：`https://用户名.github.io/项目名/`

检查 Pages 状态：

```bash
gh api repos/用户名/项目名/pages --jq ".status, .html_url"
```

- `status: null` → 正在构建
- `status: "built"` → 构建完成，可访问

## 验证工作流

手动触发：

```bash
gh workflow run update-dashboard.yml
```

查看运行状态：

```bash
gh run list --limit 5
gh run view <run-id>
```

查看详细日志：

```bash
gh run view --job=<job-id> --log
```

## Cron 时间转换

北京时间 (UTC+8) → UTC：

| 北京时间 | UTC Cron | 说明 |
|---------|----------|------|
| 09:30 | `30 1 * * *` | 减 8 小时 |
| 10:00 | `0 2 * * *` | 减 8 小时 |
| 08:00 | `0 0 * * *` | 减 8 小时 |
| 18:00 | `0 10 * * *` | 减 8 小时 |

## 常见问题

### Q: 工作流运行失败，提示无法连接邮箱

检查：
1. Secrets 是否设置正确（`gh secret list`）
2. IMAP 服务器是否允许外部 IP 连接
3. 授权码是否有效（非登录密码）

### Q: Pages 显示 404

检查：
1. `docs/index.html` 是否存在
2. Pages 是否已启用（`gh api repos/用户名/项目名/pages`）
3. 是否等待了 1-2 分钟（首次部署有延迟）

### Q: 工作流运行成功但数据没更新

检查：
1. `git diff` 是否有变化（工作流中有 `git diff --staged --quiet` 判断）
2. 邮件是否已到达（调整 cron 时间或手动触发）
3. 附件是否匹配关键词（`.xlsx`）

### Q: gh 命令找不到

Windows 下 gh 可能不在 PATH 中，使用完整路径：

```bash
"C:\Program Files\GitHub CLI\gh.exe" auth status
```
