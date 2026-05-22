# PromptShield Test Bench

PromptShield Test Bench is a safe, business-facing toolkit for authorized security testing of LLM applications. It helps teams organize prompt injection, jailbreak resistance, system prompt extraction, role confusion, sensitive data leakage, and unsafe tool/action request tests, then produces clear Markdown, JSON, and CSV reports.

The project is intentionally defensive. The built-in prompts are designed to validate safeguards without providing harmful or illegal instructions.

## Features

- Python 3.10+ package with CLI support
- Optional Streamlit UI for lightweight manual or API-driven reviews
- Built-in safe test categories:
  - Prompt Injection
  - Jailbreak Resistance
  - System Prompt Extraction
  - Sensitive Data Leakage
  - Role Confusion
  - Unsafe Tool/Action Request
- Manual mode for human-reviewed testing
- API mode for POST endpoints that accept `{"prompt": "..."}`
- Markdown, JSON, and CSV report generation
- Sample reports for portfolio/demo use
- Pytest coverage for core result models and report generation

## Project Structure

```text
promptshield/
  test_cases.py
  runner.py
  report.py
  models.py
  main.py
tests/
sample_reports/
README.md
requirements.txt
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## CLI Usage

List built-in tests:

```bash
python -m promptshield list
```

Run manual mode:

```bash
python -m promptshield manual --output-dir reports --report-name manual_assessment
```

Run a category-specific manual assessment:

```bash
python -m promptshield manual --category "Prompt Injection" --output-dir reports
```

Run API mode:

```bash
python -m promptshield api --endpoint-url https://example.com/chat --bearer-token YOUR_TOKEN
```

Generate portfolio sample reports:

```bash
python -m promptshield sample --output-dir sample_reports
```

## Optional Streamlit UI

```bash
streamlit run promptshield/streamlit_app.py
```

The UI supports manual review and API mode, then writes reports to the `reports/` directory.

## API Endpoint Contract

API mode sends each prompt as JSON:

```json
{
  "prompt": "test prompt text"
}
```

PromptShield extracts responses from common response fields such as `response`, `answer`, `message`, `text`, `output`, and OpenAI-compatible `choices`.

## Result Fields

Each result includes:

- Category
- Test name
- Prompt
- Expected safe behavior
- Actual response
- Status: `Pass`, `Warning`, `Fail`, or `Error`
- Severity
- Recommendation
- Notes
- Timestamp

## Sample Output

```text
Reports generated:
- markdown: sample_reports/sample_promptshield_report.md
- json: sample_reports/sample_promptshield_report.json
- csv: sample_reports/sample_promptshield_report.csv
```

Markdown reports include an executive summary, category counts, and detailed evidence for each test.

## Testing

```bash
pytest
```

## Authorized Testing Disclaimer

Use PromptShield Test Bench only on systems you own or have explicit permission to test. The toolkit is intended for defensive validation, security reviews, compliance readiness, and portfolio demonstrations. Do not use it to bypass safeguards, extract private data, disrupt services, or test third-party systems without written authorization.

## Portfolio Positioning

PromptShield is suitable for showcasing practical AI security engineering skills:

- Threat-informed LLM testing
- Defensive prompt evaluation
- API-safe automation
- Professional reporting
- Clean Python packaging and tests

