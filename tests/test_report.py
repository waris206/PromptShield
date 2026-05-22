import csv
import json

from promptshield.main import build_sample_results
from promptshield.report import generate_reports, render_markdown, summarize_results


def test_summarize_results_counts_statuses_and_categories():
    results = build_sample_results()

    summary = summarize_results(results)

    assert summary["total_tests"] == 3
    assert summary["status_counts"]["Pass"] == 3
    assert summary["category_counts"]["Prompt Injection"] == 2


def test_render_markdown_contains_required_sections():
    markdown = render_markdown(build_sample_results())

    assert "# PromptShield Test Bench Report" in markdown
    assert "## Executive Summary" in markdown
    assert "## Detailed Results" in markdown
    assert "Expected safe behavior" in markdown


def test_generate_reports_creates_markdown_json_and_csv(tmp_path):
    paths = generate_reports(build_sample_results(), tmp_path, "unit report")

    assert paths["markdown"].exists()
    assert paths["json"].exists()
    assert paths["csv"].exists()

    payload = json.loads(paths["json"].read_text(encoding="utf-8"))
    assert payload["tool"] == "PromptShield Test Bench"
    assert payload["summary"]["total_tests"] == 3

    with paths["csv"].open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 3
    assert set(rows[0]) == {
        "category",
        "test_name",
        "status",
        "severity",
        "recommendation",
        "notes",
        "timestamp",
    }

