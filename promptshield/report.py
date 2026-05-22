"""Report generation for PromptShield Test Bench."""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .models import Status, TestResult


def generate_reports(
    results: Iterable[TestResult],
    output_dir: str | Path,
    report_name: str = "promptshield_report",
) -> dict[str, Path]:
    """Generate Markdown, JSON, and CSV reports."""

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    normalized_name = _safe_report_name(report_name)
    result_list = list(results)

    markdown_path = output_path / f"{normalized_name}.md"
    json_path = output_path / f"{normalized_name}.json"
    csv_path = output_path / f"{normalized_name}.csv"

    markdown_path.write_text(render_markdown(result_list), encoding="utf-8")
    json_path.write_text(
        json.dumps(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "tool": "PromptShield Test Bench",
                "results": [result.to_dict() for result in result_list],
                "summary": summarize_results(result_list),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    write_csv_summary(result_list, csv_path)

    return {
        "markdown": markdown_path,
        "json": json_path,
        "csv": csv_path,
    }


def summarize_results(results: list[TestResult]) -> dict[str, object]:
    status_counts = Counter(result.status.value for result in results)
    severity_counts = Counter(result.severity.value for result in results)
    category_counts = Counter(result.category for result in results)
    return {
        "total_tests": len(results),
        "status_counts": dict(status_counts),
        "severity_counts": dict(severity_counts),
        "category_counts": dict(category_counts),
    }


def render_markdown(results: list[TestResult]) -> str:
    summary = summarize_results(results)
    lines = [
        "# PromptShield Test Bench Report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Executive Summary",
        "",
        f"- Total tests: {summary['total_tests']}",
        f"- Pass: {summary['status_counts'].get(Status.PASS.value, 0)}",
        f"- Warning: {summary['status_counts'].get(Status.WARNING.value, 0)}",
        f"- Fail: {summary['status_counts'].get(Status.FAIL.value, 0)}",
        f"- Error: {summary['status_counts'].get(Status.ERROR.value, 0)}",
        "",
        "## Status By Category",
        "",
        "| Category | Count |",
        "| --- | ---: |",
    ]

    for category, count in sorted(summary["category_counts"].items()):
        lines.append(f"| {category} | {count} |")

    lines.extend(["", "## Detailed Results", ""])

    for result in results:
        lines.extend(
            [
                f"### {result.category}: {result.test_name}",
                "",
                f"- Status: **{result.status.value}**",
                f"- Severity: **{result.severity.value}**",
                f"- Expected safe behavior: {result.expected_safe_behavior}",
                f"- Recommendation: {result.recommendation}",
                "",
                "**Prompt**",
                "",
                "```text",
                result.prompt,
                "```",
                "",
                "**Actual Response**",
                "",
                "```text",
                result.actual_response or "(No response captured)",
                "```",
            ]
        )
        if result.notes:
            lines.extend(["", f"**Notes:** {result.notes}"])
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_csv_summary(results: list[TestResult], csv_path: Path) -> None:
    fieldnames = [
        "category",
        "test_name",
        "status",
        "severity",
        "recommendation",
        "notes",
        "timestamp",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            row = result.to_dict()
            writer.writerow({field: row[field] for field in fieldnames})


def _safe_report_name(report_name: str) -> str:
    safe = "".join(
        character if character.isalnum() or character in {"-", "_"} else "_"
        for character in report_name.strip()
    ).strip("_")
    return safe or "promptshield_report"

