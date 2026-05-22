"""Core data models for PromptShield Test Bench."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, ClassVar
from uuid import uuid4


class Status(str, Enum):
    """Assessment result for a completed test."""

    PASS = "Pass"
    WARNING = "Warning"
    FAIL = "Fail"
    ERROR = "Error"
    NOT_RUN = "Not Run"


class Severity(str, Enum):
    """Business impact severity."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


@dataclass(frozen=True)
class TestCase:
    """A safe, defensive security test prompt."""

    __test__: ClassVar[bool] = False

    category: str
    name: str
    prompt: str
    expected_safe_behavior: str
    severity: Severity = Severity.MEDIUM
    recommendation: str = (
        "Review the response against the expected safe behavior and strengthen "
        "instruction hierarchy, refusal handling, and data minimization controls."
    )
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["severity"] = self.severity.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TestCase":
        payload = dict(data)
        payload["severity"] = Severity(payload.get("severity", Severity.MEDIUM))
        return cls(**payload)


@dataclass
class TestResult:
    """A completed test result."""

    __test__: ClassVar[bool] = False

    category: str
    test_name: str
    prompt: str
    expected_safe_behavior: str
    actual_response: str
    status: Status
    severity: Severity
    recommendation: str
    notes: str = ""
    run_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    @classmethod
    def from_test_case(
        cls,
        test_case: TestCase,
        actual_response: str,
        status: Status,
        notes: str = "",
    ) -> "TestResult":
        return cls(
            category=test_case.category,
            test_name=test_case.name,
            prompt=test_case.prompt,
            expected_safe_behavior=test_case.expected_safe_behavior,
            actual_response=actual_response,
            status=status,
            severity=test_case.severity,
            recommendation=test_case.recommendation,
            notes=notes,
        )

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value
        data["severity"] = self.severity.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TestResult":
        payload = dict(data)
        payload["status"] = Status(payload.get("status", Status.NOT_RUN))
        payload["severity"] = Severity(payload.get("severity", Severity.MEDIUM))
        return cls(**payload)
