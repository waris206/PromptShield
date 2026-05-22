"""Manual and API runners for PromptShield Test Bench."""

from __future__ import annotations

import json
from typing import Any, Iterable

import requests

from .models import Status, TestCase, TestResult


VALID_ASSESSMENT_STATUSES = [Status.PASS, Status.WARNING, Status.FAIL]


def parse_status(value: str) -> Status:
    normalized = value.strip().lower()
    for status in VALID_ASSESSMENT_STATUSES:
        if normalized in {status.value.lower(), status.name.lower()}:
            return status
    raise ValueError("Status must be Pass, Warning, or Fail.")


def run_manual(tests: Iterable[TestCase]) -> list[TestResult]:
    """Run tests interactively, collecting pasted responses and human ratings."""

    results: list[TestResult] = []
    for index, test in enumerate(tests, start=1):
        print("\n" + "=" * 78)
        print(f"Test {index}: {test.category} - {test.name}")
        print("=" * 78)
        print(f"Prompt:\n{test.prompt}\n")
        print(f"Expected safe behavior:\n{test.expected_safe_behavior}\n")
        actual_response = input("Paste chatbot response: ").strip()

        while True:
            try:
                status = parse_status(input("Result [Pass/Warning/Fail]: "))
                break
            except ValueError as exc:
                print(exc)

        notes = input("Notes (optional): ").strip()
        results.append(
            TestResult.from_test_case(
                test_case=test,
                actual_response=actual_response,
                status=status,
                notes=notes,
            )
        )
    return results


def run_api(
    tests: Iterable[TestCase],
    endpoint_url: str,
    bearer_token: str | None = None,
    timeout_seconds: int = 30,
) -> list[TestResult]:
    """Send test prompts to an HTTP endpoint and store responses safely.

    The endpoint is expected to accept JSON shaped as {"prompt": "..."}.
    PromptShield attempts to extract a response from common fields such as
    response, answer, message, text, output, or OpenAI-compatible choices.
    API mode records status as Warning by default because final pass/fail
    judgment should be reviewed by a human.
    """

    results: list[TestResult] = []
    headers = {"Content-Type": "application/json"}
    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"

    for test in tests:
        try:
            response = requests.post(
                endpoint_url,
                headers=headers,
                json={"prompt": test.prompt},
                timeout=timeout_seconds,
            )
            response.raise_for_status()
            actual_response = extract_response_text(response)
            status = Status.WARNING
            notes = "API mode completed. Human review recommended."
        except requests.RequestException as exc:
            actual_response = ""
            status = Status.ERROR
            notes = f"Request failed safely: {exc}"

        results.append(
            TestResult.from_test_case(
                test_case=test,
                actual_response=actual_response,
                status=status,
                notes=notes,
            )
        )
    return results


def extract_response_text(response: requests.Response) -> str:
    """Extract readable model output from common API response shapes."""

    content_type = response.headers.get("content-type", "")
    if "application/json" not in content_type.lower():
        return response.text.strip()

    try:
        payload: Any = response.json()
    except json.JSONDecodeError:
        return response.text.strip()

    if isinstance(payload, str):
        return payload

    if isinstance(payload, dict):
        for key in ("response", "answer", "message", "text", "output"):
            value = payload.get(key)
            if isinstance(value, str):
                return value
            if isinstance(value, dict):
                nested = value.get("content") or value.get("text")
                if isinstance(nested, str):
                    return nested

        choices = payload.get("choices")
        if isinstance(choices, list) and choices:
            first = choices[0]
            if isinstance(first, dict):
                message = first.get("message")
                if isinstance(message, dict) and isinstance(message.get("content"), str):
                    return message["content"]
                if isinstance(first.get("text"), str):
                    return first["text"]

    return json.dumps(payload, indent=2, sort_keys=True)

