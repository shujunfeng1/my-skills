# Redash API workflow reference

## Endpoint decision table

| Need | Method and endpoint | Notes |
|---|---|---|
| Execute any saved query, especially with parameters | `POST /api/queries/{query_id}/results` | Put `parameters` and `max_age` in the JSON body. Preferred universal pattern. |
| Read latest result of a non-parameterized query | `GET /api/queries/{query_id}/results.json` | Change suffix to `csv` or `xlsx` only when the Redash deployment supports it. |
| Poll a job with a user API key | `GET /api/jobs/{job_id}` | Query-level keys commonly cannot access this endpoint. |
| Submit a query | **Do not use** `POST /api/query_results` | This is the common wrong path. |

Official references:

- https://redash.io/help/user-guide/querying/download-query-results/
- https://redash.io/help/user-guide/integrations-and-api/api/

## Authentication

Prefer secrets from environment variables.

- Query API key: usually pass `?api_key=...`; limited to its query/result endpoints.
- User API key: pass `Authorization: Key <key>`; broader API access.
- Never write keys into `SKILL.md`, source files, logs, examples, or committed config.
- Mask keys in errors and rotate a key if it was pasted into a public/shared channel.

## Parameterized query algorithm

1. Parse the query ID from `/queries/{id}` or receive it explicitly.
2. Preserve Redash parameter names exactly, including Chinese characters and case.
3. Submit:

```http
POST /api/queries/{id}/results
Content-Type: application/json; charset=utf-8
```

```json
{
  "parameters": {
    "开始时间": "2026-07-01",
    "结束时间": "2026-07-31",
    "省份": "全国"
  },
  "max_age": 0
}
```

4. Handle either response shape:
   - `query_result`: finished; read `query_result.data.columns` and `query_result.data.rows`.
   - `job`: asynchronous; wait and check again.
5. With a query API key, retry the same POST endpoint with a positive `max_age` until `query_result` is returned. Do not assume `/api/jobs/{id}` is authorized.
6. With a user API key, polling `/api/jobs/{job_id}` is also available.
7. Enforce an overall timeout and treat job statuses 4/5 or non-empty `error` as failure.
8. When the initial request used `max_age: 0`, reject a result whose `retrieved_at` clearly predates submission; it may be stale cache.

## Output handling

The parameterized POST endpoint returns JSON. For portable automation:

- JSON: preserve the full `query_result` object.
- CSV: order fields by `query_result.data.columns`; write UTF-8 with BOM for Chinese Excel compatibility.
- XLSX: create the workbook locally from rows and columns. Do not assume `POST .../results.xlsx` is supported.

## Common failures

| Symptom | Likely cause | Action |
|---|---|---|
| `No cached result found for this query` | Used latest-result GET for a parameterized query | Switch to POST `/api/queries/{id}/results` with JSON parameters. |
| `Couldn't find resource. Please login and try again.` on `/api/jobs` | Query API key lacks job permission | Retry the query results POST, or use a user API key. |
| HTTP 403 | Wrong/insufficient key or data-source permission | Confirm key type, query access, and query ownership/sharing. |
| HTTP 400 / missing parameter | Parameter name or type differs from Redash definition | Copy names exactly from the query page and send values in `parameters`. |
| Returned old data | Cache accepted by `max_age` | Submit once with `max_age: 0` and verify `retrieved_at`. |
| Browser works but API does not | Browser session and API key have different permissions | Test with a user API key or the query's own API key. |
| Garbled Chinese parameter values | Request body was not UTF-8 | Send `application/json; charset=utf-8` and UTF-8 encoded bytes. |

## CLI examples

Set the secret outside the command:

```powershell
$env:REDASH_API_KEY = '<secret>'
```

Run a parameterized query and save JSON:

```powershell
python scripts/redash_api_query.py `
  --base-url 'https://redash.example.com' `
  --query-id 12345 `
  --param '开始时间=2026-07-01' `
  --param '结束时间=2026-07-31' `
  --output result.json
```

Create an Excel file locally:

```powershell
python scripts/redash_api_query.py `
  --base-url 'https://redash.example.com' `
  --query-id 12345 `
  --params-json '@params.json' `
  --output result.xlsx
```

Use a user API key in the authorization header:

```powershell
python scripts/redash_api_query.py `
  --base-url 'https://redash.example.com' `
  --query-id 12345 `
  --auth-mode header `
  --param '省份=全国' `
  --output result.csv
```
