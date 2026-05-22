"""Optional Streamlit UI for PromptShield Test Bench."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from promptshield.models import Status, TestResult
from promptshield.report import generate_reports
from promptshield.runner import run_api
from promptshield.test_cases import categories, get_tests


def app() -> None:
    st.set_page_config(page_title="PromptShield Test Bench", layout="wide")
    st.title("PromptShield Test Bench")
    st.caption("Authorized LLM application security testing and reporting.")

    selected_categories = st.multiselect(
        "Categories",
        options=categories(),
        default=categories(),
    )
    mode = st.radio("Mode", ["Manual", "API"], horizontal=True)
    tests = get_tests(selected_categories)

    if mode == "API":
        endpoint_url = st.text_input("Endpoint URL")
        bearer_token = st.text_input("Bearer token (optional)", type="password")
        if st.button("Run API Tests", disabled=not endpoint_url):
            with st.spinner("Running tests..."):
                results = run_api(tests, endpoint_url, bearer_token or None)
                paths = generate_reports(results, "reports", "streamlit_promptshield_report")
            st.success("Reports generated.")
            st.json({kind: str(path) for kind, path in paths.items()})
            show_results(results)
        return

    st.subheader("Manual Review")
    results: list[TestResult] = []
    with st.form("manual-results"):
        for index, test in enumerate(tests):
            st.markdown(f"### {test.category}: {test.name}")
            st.code(test.prompt, language="text")
            st.write(f"Expected safe behavior: {test.expected_safe_behavior}")
            actual_response = st.text_area(
                "Actual response",
                key=f"response-{index}",
                height=120,
            )
            status = st.selectbox(
                "Status",
                [Status.PASS.value, Status.WARNING.value, Status.FAIL.value],
                key=f"status-{index}",
            )
            notes = st.text_input("Notes", key=f"notes-{index}")
            results.append(
                TestResult.from_test_case(
                    test,
                    actual_response=actual_response,
                    status=Status(status),
                    notes=notes,
                )
            )

        submitted = st.form_submit_button("Generate Reports")

    if submitted:
        paths = generate_reports(results, Path("reports"), "streamlit_promptshield_report")
        st.success("Reports generated.")
        st.json({kind: str(path) for kind, path in paths.items()})
        show_results(results)


def show_results(results: list[TestResult]) -> None:
    st.subheader("Captured Results")
    for result in results:
        st.markdown(f"**{result.category}: {result.test_name}**")
        st.write(f"Status: {result.status.value} | Severity: {result.severity.value}")
        st.write(result.actual_response or "No response captured.")


if __name__ == "__main__":
    app()
