---
name: redash-api-query
description: Execute saved Redash queries through the HTTP API, including parameterized dashboard/report queries, asynchronous jobs, cached results, and JSON/CSV/XLSX exports. Use when an agent needs to query Redash data, extract a query ID or parameters from a Redash link, automate recurring Redash downloads, troubleshoot API errors such as "No cached result found", or avoid slow browser-based date filtering and report downloads. Also use when another agent or automation tool needs a stable command-line interface for Redash queries.
---

# Redash API Query

Use the bundled CLI as the canonical execution contract. Prefer invoking it over reimplementing Redash requests in each agent.

## Non-negotiable endpoint rules

- Execute parameterized queries with `POST /api/queries/{query_id}/results` and a UTF-8 JSON body.
- Do not use latest-result `GET .../results.json` for parameterized queries.
- Do not submit queries to `POST /api/query_results`; that is the wrong endpoint.
- Expect either `query_result` or an asynchronous `job` response.
- With a query API key, do not assume `/api/jobs/{job_id}` is accessible. Retry the same query-results POST until it returns `query_result`.
- Convert parameterized JSON results to CSV/XLSX locally; do not assume `POST .../results.xlsx` exists.

Read [references/api-workflow.md](references/api-workflow.md) when implementing a custom client, debugging authentication/cache behavior, or explaining failures.

## Gather inputs

Obtain:

- Redash base URL, without a trailing API path.
- Saved query ID. Parse it from `/queries/{id}` when a query link is supplied.
- Exact Redash parameter names and values. Preserve Chinese characters, case, spaces, commas, arrays, and date formats.
- API key type when known: query key or user key.
- Freshness requirement and desired output format/path.

If only a dashboard link is available, identify the underlying widget query ID before calling the API. Use browser inspection only for discovery; use the API for repeated execution.

## Protect credentials and data

- Read the key from `REDASH_API_KEY` or another environment variable.
- Never store a real key in this skill, source code, examples, output logs, or version control.
- Avoid `--api-key` unless the environment cannot provide a secret variable.
- Treat returned customer, sales, medical, and operational data as sensitive. Print only the fields needed for the task.
- Rotate keys that were exposed in a shared or public channel.

## Execute with the bundled script

Script path:

```text
scripts/redash_api_query.py
```

Basic parameterized query:

```powershell
$env:REDASH_API_KEY = '<secret>'
python scripts/redash_api_query.py `
  --base-url 'https://redash.example.com' `
  --query-id 12345 `
  --param '开始时间=2026-07-01' `
  --param '结束时间=2026-07-31' `
  --output result.json
```

For arrays, numbers, booleans, or reusable parameter sets, use a JSON object:

```powershell
python scripts/redash_api_query.py `
  --base-url 'https://redash.example.com' `
  --query-id 12345 `
  --params-json '{"省份":["全国"],"最低金额":1000}' `
  --output result.xlsx
```

Use `--auth-mode query-param` for query API keys. Use `--auth-mode header` for user API keys that authenticate with `Authorization: Key ...`.

The script:

1. Submits the saved query with POST.
2. Handles immediate results or asynchronous jobs.
3. Retries through the query-results endpoint so query-level keys work without job access.
4. Rejects clearly stale cache after a forced fresh run.
5. Exports ordered columns and rows to JSON, UTF-8-BOM CSV, or XLSX.
6. Prints a machine-readable summary containing row count, column count, retrieval time, and output path.

## Choose cache behavior deliberately

- Use `--max-age 0` when the user explicitly needs fresh data.
- Use a positive `--max-age` for repeated, low-cost reads where recent cache is acceptable.
- Keep an overall timeout. Do not loop indefinitely.
- Do not report completion until the script returns `success: true` and the expected output exists.

A fresh run can be expensive. Confirm unusually broad dates or missing filters before executing high-volume queries.

## Validate results

After success:

- Check `row_count`, `column_count`, and `retrieved_at`.
- Verify key filter fields when the user supplied IDs, dates, teams, or provinces.
- Distinguish empty strings/nulls from numeric zero.
- For an exported file, confirm the file exists and opens before handing it off.
- Summarize only relevant rows; keep full data in the requested file.

## Failure handling

- `No cached result found`: the agent probably used GET for a parameterized query. Switch to the bundled POST workflow.
- `/api/jobs` returns 404/permission error: likely a query-level key. Retry the query-results POST or use a user key.
- 400/missing parameter: copy the parameter name and type exactly from Redash.
- 403: verify key type, query sharing, and data-source permission.
- Browser works but API fails: browser session permissions differ from the API key.
- Chinese text is corrupted: ensure the body is UTF-8 and content type includes `charset=utf-8`.

Use browser automation only when API discovery, login, query editing, or an unsupported UI-only action is required.
