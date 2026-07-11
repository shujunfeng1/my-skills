# 配置文件指南

## settings.json 完整说明

```json
{
  "email": {
    "imap_server": "",           // IMAP 服务器地址（本地开发填，GitHub Actions 用 Secrets）
    "imap_port": 993,            // IMAP 端口，通常 993 (SSL)
    "email_account": "",         // 邮箱账号
    "email_password": "",        // IMAP 授权码（非登录密码）
    "sender_filter": "",         // 发件人筛选（可选，留空则不筛选）
    "subject_filter": "关键词",   // 邮件主题关键词
    "attachment_keyword": ".xlsx" // 附件文件扩展名
  },
  "excel": {
    "sheet_name": "Sheet名",     // 要读取的 Sheet 名
    "field_mapping": {
      "看板字段名": "Excel列名"   // 映射关系，可按列名或列字母
    },
    "blank_replacement": "公海",  // 空白填充值
    "blank_fields": ["字段1"]     // 需要空白填充的字段列表
  },
  "dashboard": {
    "grouping_fields": ["字段1", "字段2", "字段3"],  // 聚合表分组层级
    "metrics": {
      "指标名": {
        "column": "列名",  // 对应 Excel 中的列
        "agg": "nunique"   // 聚合方式：nunique(去重计数) / count(计数) / sum(求和)
      }
    },
    "filter_fields": ["字段1", "字段2"],  // 筛选器字段
    "chart_fields": ["字段1", "字段2"]     // 图表涉及的字段
  }
}
```

## 聚合方式说明

| agg 值 | 含义 | 适用场景 |
|--------|------|---------|
| `nunique` | 去重计数 | 客户数、销售数等需要去重的指标 |
| `count` | 计数（不去重） | 订单数等不需要去重的指标 |
| `sum` | 求和 | 金额、GMV 等数值型指标 |

## 字段映射示例

以卡单数据为例：

```json
"field_mapping": {
  "客户ID": "A",
  "客户省份": "D",
  "订单编号": "E",
  "实付GMV": "G",
  "异常原因分类": "N",
  "业绩归属": "O",
  "下单BD工号": "Q",
  "下单BD组别": "S",
  "大区": "T"
}
```

> 注意：`excel_parser.py` 中使用 pandas 的 `read_excel` 读取，`field_mapping` 的值应与 Excel 列名一致（不是列字母）。列字母仅用于与用户沟通时定位。

## GitHub Secrets 对应关系

| Secret 名称 | 对应 settings.json 字段 | 环境变量名 |
|-------------|----------------------|-----------|
| IMAP_SERVER | email.imap_server | IMAP_SERVER |
| IMAP_PORT | email.imap_port | IMAP_PORT |
| EMAIL_ACCOUNT | email.email_account | EMAIL_ACCOUNT |
| EMAIL_PASSWORD | email.email_password | EMAIL_PASSWORD |

`email_reader.py` 中的 `connect_mailbox` 函数会优先从环境变量读取，本地开发时从 settings.json 读取。
