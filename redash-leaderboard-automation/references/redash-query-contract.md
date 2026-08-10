# Redash API与查询契约

## API执行规则

参数化查询统一使用：

```http
POST /api/queries/{query_id}/results
```

请求体：

```json
{
  "parameters": {"api_date": "2026-08-10"},
  "max_age": 0
}
```

- 查询级Key：通常使用`?api_key=...`。
- 用户级Key：使用`Authorization: Key ...`。
- 未知类型：先查询参数方式，404后尝试请求头方式。
- 返回`job`时继续轮询；查询级Key可能无权读取`/api/jobs/{id}`，可重复POST查询结果接口。
- 强制刷新后验证`retrieved_at`不早于提交时间，避免误取旧缓存。
- 参数化查询不要依赖`GET .../results.json`。

本Skill附带`scripts/redash_api_query.py`作为标准执行器。

## API专用查询推荐形态

### 日期参数

把可推导的多个日期参数合并为：

```sql
{{ api_date }}  -- Text，格式YYYY-MM-DD
```

例如：

```sql
date(event_time) = STR_TO_DATE('{{ api_date }}','%Y-%m-%d')
```

月份从`api_date`推导：

```sql
DATE_FORMAT(STR_TO_DATE('{{ api_date }}','%Y-%m-%d'),'%Y-%m')
```

### 人员主表

需要挂0时，必须从完整人员范围出发：

```sql
active_people p
LEFT JOIN daily_metrics m ON p.person_id = m.person_id
```

不要只从行为/订单表出发，否则没有行为的人不会返回，无法统计挂0。

### 输出粒度

推荐一名人员一行，至少输出：

```text
person_id
person_name
hire_date
active_status（或SQL已固定只在职）
province
team
原始数值指标
```

比率同时输出分子和分母：

```text
拜访客户数
拜访下单客户数
```

不要只输出`35.00%`字符串，否则无法正确聚合。

### 数据范围

- 业务范围固定时可在SQL中使用白名单，减少仪表盘参数依赖。
- 业务范围需要变化时使用普通Text参数，不要依赖查询型下拉。
- 测试客户、测试人员、无效订单等排除逻辑必须写入SQL或明确的配置白名单。

## 常见错误

| 错误 | 原因 | 处理 |
|---|---|---|
| No cached result found | 对参数化查询用了GET | 改用POST并传参数 |
| Missing parameter value | 参数缺失或名称不一致 | 从SQL复制精确名称 |
| 404 Couldn't find resource | Key类型或查询不匹配 | 核对查询ID；尝试query-param/header；检查是否粘贴完整URL |
| 500 Internal Server Error | 查询执行、数据源或复杂参数失败 | 在Redash页面手动运行；改造为普通参数；查看页面详细错误 |
| 数据行数看似正确但人员不一致 | 人员条件、部门映射或唯一键不同 | 比较唯一键集合和关键分组，不只比较总数 |
| 比率聚合不正确 | 平均了个人百分比 | 使用分子合计/分母合计 |

## 安全

- Key从环境变量读取。
- 接受完整API URL时只在内存中提取`api_key`。
- 日志不输出请求URL、Key、Webhook或原始行样例。
- 原始JSON写入临时目录，校验后删除。
- Key进入聊天、日志或Git历史后建议轮换。
