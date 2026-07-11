# 踩坑记录

## 1. IMAP 中文主题搜索报错

**现象**：`imaplib` 搜索中文邮件主题时报错 `could not parse command`。

**原因**：`imaplib` 默认使用 ASCII 编码，无法处理非 ASCII 字符。

**解决**：
```python
mail._encoding = "utf-8"
mail.search("UTF-8", "SUBJECT", '"中文关键词"')
```

注意：`search` 的第一个参数是 charset，第二个参数起是搜索条件。

## 2. GitHub Actions Cron 时区

**现象**：设定的北京时间 9:30 触发，实际在 17:30 才触发。

**原因**：GitHub Actions 的 cron 使用 UTC 时区，直接写 `30 9 * * *` 会在 UTC 9:30（北京时间 17:30）触发。

**解决**：北京时间 = UTC + 8，所以北京时间 9:30 = UTC 1:30，cron 应写 `30 1 * * *`。

## 3. IMAP 日期搜索跨天问题

**现象**：GitHub Actions runner 在 UTC 1:30 执行（北京时间 9:30），此时 IMAP 服务器的"今天"可能还是 UTC 时间的"昨天"。

**解决**：搜索逻辑加三层兜底：
1. 先搜今天的邮件
2. 没结果则搜昨天的
3. 还没结果则取最近所有匹配邮件的最新一封

```python
# 今天
status, ids = mail.search("UTF-8", "ON", today, "SUBJECT", f'"{keyword}"')
# 昨天
if not ids[0]:
    status, ids = mail.search("UTF-8", "ON", yesterday, "SUBJECT", f'"{keyword}"')
# 最近所有
if not ids[0]:
    status, ids = mail.search("UTF-8", "SUBJECT", f'"{keyword}"')
    ids = ids[0].split()[-1:]  # 取最后一封
```

## 4. pandas NaN 无法 JSON 序列化

**现象**：`json.dump()` 报错 `Object of type Timestamp is not JSON serializable` 或 `NaN` 出现在 JSON 中。

**原因**：pandas 的 `NaN`、`Timestamp`、`numpy.int64` 等类型无法被标准 `json` 模块序列化。

**解决**：在 `data_processor.py` 中逐行处理，转为 Python 原生类型：
```python
for row in data:
    for key, val in row.items():
        if pd.isna(val):
            row[key] = ""
        elif isinstance(val, float):
            row[key] = round(val, 2)
        elif isinstance(val, (int, np.integer)):
            row[key] = int(val)
        else:
            row[key] = str(val)
```

## 5. 饼图标签重叠

**现象**：分类标签较长时（如"客户异常/资质过期"），饼图的图例和饼图本身重叠。

**原因**：容器宽度有限，长标签在右侧垂直排列时超出容器范围，与饼图重叠。

**解决**：改为横向柱状图，标签放 Y 轴（自动截断），数值标在柱状条右侧。或者将图例放底部：
```javascript
legend: {
    type: 'scroll',
    bottom: 0,
    left: 'center'
}
```

## 6. Flask 端口占用

**现象**：Flask 开发服务器异常退出后，端口 5000 被旧进程占用，新启动的服务报 `Address already in use`。

**解决**：
```powershell
# 查找占用进程
Get-NetTCPConnection -LocalPort 5000 | Select-Object OwningProcess
# 杀掉进程
Stop-Process -Id <pid> -Force
```

注意：`taskkill` 在 Git Bash 中可能无效，建议用 PowerShell。

## 7. 空白值处理不完整

**现象**：Excel 中的空白单元格在 pandas 中可能表现为 `NaN`、`""`、`" "`、`"nan"`、`"None"` 等多种形式。

**解决**：统一处理所有可能的空白值：
```python
df[field] = df[field].fillna("公海")
df[field] = df[field].astype(str).str.strip()
df[field] = df[field].replace("", "公海")
df[field] = df[field].replace("nan", "公海")
df[field] = df[field].replace("None", "公海")
```

## 8. GitHub Pages 首次部署延迟

**现象**：启用 Pages 后立即访问返回 404。

**原因**：Pages 首次构建需要 1-2 分钟。

**解决**：通过 API 检查状态，`status: "built"` 后再访问：
```bash
gh api repos/用户名/项目名/pages --jq ".status"
```

## 9. gh CLI 不在 PATH 中

**现象**：安装 GitHub CLI 后，PowerShell 中 `gh` 命令不可用。

**解决**：使用完整路径或手动添加到 PATH：
```powershell
# 使用完整路径
& "C:\Program Files\GitHub CLI\gh.exe" auth status

# 或添加到当前会话 PATH
$env:PATH += ";C:\Program Files\GitHub CLI"
```

## 10. git commit 失败：Author identity unknown

**现象**：`git commit` 报错 `unable to auto-detect email address`。

**解决**：配置 git 用户信息：
```bash
git config user.name "用户名"
git config user.email "邮箱"
```

或使用 GitHub 的 noreply 邮箱：
```bash
git config user.email "用户名@users.noreply.github.com"
```
