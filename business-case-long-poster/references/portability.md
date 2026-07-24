# 跨 Agent 工具使用

该技能以 `SKILL.md` 为唯一主入口，其他目录使用相对路径，因此可以在不同 Agent 工具间迁移。

## 支持 Skill 文件夹的工具

将整个 `business-case-long-poster/` 文件夹复制到工具的技能目录，确保 `SKILL.md` 位于文件夹根目录。工具若不识别 `agents/openai.yaml`，可直接忽略。

## 只支持项目规则的工具

把 `SKILL.md` 内容放入项目规则或系统指令文件，并保留：

- `references/design-system.md`
- `references/content-framework.md`
- `assets/business-case-long-poster-template.html`

在规则中注明这些文件的相对路径。

## 只支持聊天或文件上传的工具

上传整个技能文件夹；若只能上传少量文件，至少提供：

1. `SKILL.md`
2. `references/design-system.md`
3. `references/content-framework.md`
4. `assets/business-case-long-poster-template.html`

## 工具能力差异

- 有浏览器自动化：必须生成 HTML 和完整 PNG 长图并做视觉检查。
- 只有文件编辑能力：生成 HTML，明确说明 PNG 需要在浏览器工具中补充。
- 不能运行 Python：跳过校验脚本，按 SKILL.md 的检查清单人工验证。
- 支持自定义命令：可运行 `scripts/validate_poster.py` 做基础检查。

## 可移植性约束

- 不在技能文件中写用户电脑的绝对路径。
- 不依赖专属 MCP、插件或云服务。
- 不要求联网下载字体或前端库。
- 产品专属元数据只能放在 `agents/` 等适配目录，不能成为主流程依赖。
