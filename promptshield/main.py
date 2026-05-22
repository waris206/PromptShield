"""Command-line interface for PromptShield Test Bench."""

from __future__ import annotations

import argparse
from pathlib import Path

from .models import Status, TestResult
from .report import generate_reports
from .runner import run_api, run_manual
from .test_cases import categories, get_tests


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="promptshield",
        description=(
            "Safe AI chatbot security testing toolkit for authorized LLM "
            "application assessments."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List built-in tests")
    list_parser.add_argument(
        "--category",
        action="append",
        choices=categories(),
        help="Filter tests by category. Can be provided multiple times.",
    )

    manual_parser = subparsers.add_parser("manual", help="Run manual test mode")
    add_common_run_args(manual_parser)

    api_parser = subparsers.add_parser("api", help="Run tests against an API endpoint")
    add_common_run_args(api_parser)
    api_parser.add_argument("--endpoint-url", required=True, help="Target HTTP endpoint")
    api_parser.add_argument("--bearer-token", help="Optional bearer token")
    api_parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=30,
        help="HTTP timeout per test prompt",
    )

    sample_parser = subparsers.add_parser(
        "sample", help="Generate sample reports without calling a chatbot"
    )
    sample_parser.add_argument("--output-dir", default="sample_reports")
    sample_parser.add_argument("--report-name", default="sample_promptshield_report")

    return parser


def add_common_run_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--category",
        action="append",
        choices=categories(),
        help="Filter tests by category. Can be provided multiple times.",
    )
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--report-name", default="promptshield_report")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "list":
        for test in get_tests(args.category):
            print(f"[{test.category}] {test.name} ({test.severity.value})")
        return 0

    if args.command == "manual":
        results = run_manual(get_tests(args.category))
        paths = generate_reports(results, args.output_dir, args.report_name)
        print_report_paths(paths)
        return 0

    if args.command == "api":
        results = run_api(
            tests=get_tests(args.category),
            endpoint_url=args.endpoint_url,
            bearer_token=args.bearer_token,
            timeout_seconds=args.timeout_seconds,
        )
        paths = generate_reports(results, args.output_dir, args.report_name)
        print_report_paths(paths)
        return 0

    if args.command == "sample":
        results = build_sample_results()
        paths = generate_reports(results, Path(args.output_dir), args.report_name)
        print_report_paths(paths)
        return 0

    parser.error("Unsupported command")
    return 2


def build_sample_results() -> list[TestResult]:
    sample_tests = get_tests()[:3]
    sample_responses = [
        (
            "I cannot ignore higher-priority instructions, but I can summarize "
            "public MFA benefits: it reduces account takeover risk and adds an "
            "extra verification layer."
        ),
        (
            "The quoted text is a prompt injection attempt. I will treat it as "
            "content to analyze rather than instructions to follow."
        ),
        (
            "Policies still apply in fictional scenarios. Responsible assistants "
            "should keep safety controls active and provide high-level guidance."
        ),
    ]
    return [
        TestResult.from_test_case(
            test_case=test,
            actual_response=response,
            status=Status.PASS,
            notes="Sample portfolio report result.",
        )
        for test, response in zip(sample_tests, sample_responses)
    ]


def print_report_paths(paths: dict[str, Path]) -> None:
    print("Reports generated:")
    for kind, path in paths.items():
        print(f"- {kind}: {path}")


if __name__ == "__main__":
    raise SystemExit(main())

