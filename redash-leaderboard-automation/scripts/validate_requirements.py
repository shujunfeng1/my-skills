#!/usr/bin/env python3
"""Validate a Redash leaderboard requirements JSON file."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")
METRIC_TYPES = {"per_capita", "ratio", "sum", "average"}
DEPLOYMENTS = {"github", "local"}
SENSITIVE_KEYS = {"api_key", "webhook_url", "password", "token", "secret"}


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def scan_secrets(value: Any, path: str, errors: list[str]) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            child = f"{path}.{key}" if path else key
            if key.lower() in SENSITIVE_KEYS and item not in (None, "", "<secret>"):
                errors.append(f"{child}: store the real credential in an environment variable/Secret, not in requirements JSON")
            scan_secrets(item, child, errors)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            scan_secrets(item, f"{path}[{index}]", errors)
    elif isinstance(value, str):
        lowered = value.lower()
        if "qyapi.weixin.qq.com/cgi-bin/webhook/send?key=" in lowered:
            errors.append(f"{path}: contains a real-looking WeCom webhook URL")


def utc_cron(time_text: str, timezone: str) -> str:
    hour, minute = map(int, time_text.split(":"))
    today = dt.datetime.now(ZoneInfo(timezone)).date()
    local = dt.datetime.combine(today, dt.time(hour, minute), ZoneInfo(timezone))
    utc = local.astimezone(dt.timezone.utc)
    return f"{utc.minute} {utc.hour} * * *"


def validate(data: dict[str, Any]) -> tuple[list[str], list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    require(data.get("schema_version") == "1.0", "schema_version must be '1.0'", errors)

    project = data.get("project") or {}
    require(bool(project.get("name")), "project.name is required", errors)
    require(project.get("deployment") in DEPLOYMENTS, "project.deployment must be github or local", errors)
    timezone = project.get("timezone") or "Asia/Shanghai"
    try:
        ZoneInfo(timezone)
    except Exception:
        errors.append(f"project.timezone is invalid: {timezone}")

    redash = data.get("redash") or {}
    require(str(redash.get("base_url") or "").startswith(("http://", "https://")), "redash.base_url must be an HTTP(S) URL", errors)
    require(isinstance(redash.get("query_id"), int) and redash.get("query_id", 0) > 0, "redash.query_id must be a positive integer", errors)
    require(bool(redash.get("api_key_env")), "redash.api_key_env is required", errors)
    require(bool(redash.get("date_parameter")), "redash.date_parameter is required", errors)

    columns = data.get("columns") or {}
    require(bool(columns.get("entity_id")), "columns.entity_id is required", errors)
    require(bool(columns.get("hire_date")), "columns.hire_date is required for newcomer rules", errors)
    require(bool(columns.get("dimensions")), "columns.dimensions is required", errors)

    rules = data.get("rules") or {}
    days = rules.get("new_hire_days")
    require(isinstance(days, int) and days >= 0, "rules.new_hire_days must be a non-negative integer", errors)
    require(bool(rules.get("deduplicate_by")), "rules.deduplicate_by is required", errors)

    boards = data.get("boards") or []
    require(isinstance(boards, list) and len(boards) > 0, "boards must contain at least one board", errors)
    board_ids: set[str] = set()
    all_times: list[str] = []
    for index, board in enumerate(boards):
        prefix = f"boards[{index}]"
        board_id = str(board.get("id") or "")
        require(bool(board_id), f"{prefix}.id is required", errors)
        if board_id in board_ids:
            errors.append(f"{prefix}.id is duplicated: {board_id}")
        board_ids.add(board_id)
        require(bool(board.get("name")), f"{prefix}.name is required", errors)

        metric = board.get("metric") or {}
        metric_type = metric.get("type")
        require(metric_type in METRIC_TYPES, f"{prefix}.metric.type must be one of {sorted(METRIC_TYPES)}", errors)
        if metric_type in {"per_capita", "sum", "average"}:
            require(bool(metric.get("value_field")), f"{prefix}.metric.value_field is required", errors)
        if metric_type == "ratio":
            require(bool(metric.get("numerator_field")), f"{prefix}.metric.numerator_field is required", errors)
            require(bool(metric.get("denominator_field")), f"{prefix}.metric.denominator_field is required", errors)

        dimensions = board.get("dimensions") or []
        require(bool(dimensions), f"{prefix}.dimensions must not be empty", errors)
        for dim_index, dimension in enumerate(dimensions):
            dim_prefix = f"{prefix}.dimensions[{dim_index}]"
            require(bool(dimension.get("field")), f"{dim_prefix}.field is required", errors)
            for key in ("top", "bottom"):
                require(isinstance(dimension.get(key), int) and dimension.get(key, 0) >= 0, f"{dim_prefix}.{key} must be a non-negative integer", errors)

        zero = board.get("zero_alert") or {}
        require(bool(zero.get("field")), f"{prefix}.zero_alert.field is required", errors)
        require(zero.get("operator") in {"=", "<=", "<"}, f"{prefix}.zero_alert.operator must be =, <=, or <", errors)

        times = board.get("schedule_times") or []
        require(bool(times), f"{prefix}.schedule_times must not be empty", errors)
        for time_text in times:
            if not isinstance(time_text, str) or not TIME_RE.match(time_text):
                errors.append(f"{prefix}.schedule_times contains invalid time: {time_text!r}")
            else:
                all_times.append(time_text)

    delivery = data.get("delivery") or {}
    require(delivery.get("type") == "wecom_webhook", "delivery.type must be wecom_webhook", errors)
    require(bool(delivery.get("webhook_env")), "delivery.webhook_env is required", errors)
    scan_secrets(data, "", errors)

    if len(all_times) != len(set(all_times)):
        warnings.append("Multiple boards share one or more schedule times; decide whether to send separate messages or combine them")

    cron = {}
    if not errors:
        for time_text in sorted(set(all_times)):
            cron[time_text] = utc_cron(time_text, timezone)
    summary = {
        "project": project.get("name"),
        "deployment": project.get("deployment"),
        "timezone": timezone,
        "board_count": len(boards),
        "schedule_utc_cron": cron,
    }
    return errors, warnings, summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("requirements_json")
    args = parser.parse_args()
    path = Path(args.requirements_json)
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    errors, warnings, summary = validate(data)
    result = {"success": not errors, "errors": errors, "warnings": warnings, "summary": summary}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
