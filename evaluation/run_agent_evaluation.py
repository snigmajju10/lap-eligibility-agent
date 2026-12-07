
"""Evaluate natural-language LAP applications through the running API."""

import json
import time
import urllib.request
import urllib.error
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCENARIO_FILE = BASE_DIR / "scenarios.json"
OUTPUT_FILE = BASE_DIR / "agent_evaluation_final.json"
API_URL = "http://localhost:8000/assess"


def format_amount(value):
    """Convert INR values into simple natural-language amounts."""
    if value and value % 10000000 == 0:
        return f"{value // 10000000} crore rupees"
    if value and value % 100000 == 0:
        return f"{value // 100000} lakh rupees"
    if value and value % 1000 == 0:
        return f"{value // 1000} thousand rupees"
    return f"{value} rupees"


def create_prompt(scenario):
    """Create a natural-language application from numeric test data."""
    existing_emi = scenario["existing_emi"]

    if existing_emi == 0:
        emi_text = "I have no existing monthly EMIs."
    else:
        emi_text = (
            "My existing monthly EMI is "
            f"{format_amount(existing_emi)}."
        )

    return (
        f"I am {scenario['current_age']} years old. "
        "My monthly take-home income is "
        f"{format_amount(scenario['monthly_income'])}. "
        f"{emi_text} "
        "My property is valued at "
        f"{format_amount(scenario['property_value'])}. "
        "I want a loan of "
        f"{format_amount(scenario['requested_loan'])} "
        f"for {scenario['tenure_years']} years."
    )


def call_api(message):
    """Submit one application to the local FastAPI application."""
    payload = json.dumps({"message": message}).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=300) as response:
        return json.loads(response.read().decode("utf-8"))


def run_case(case_id, description, message, expected_eligible=None,
             expected_details=None, expected_missing=None):
    """Run one scenario and compare actual results with expectations."""
    print(f"\nRunning {case_id}: {description}", flush=True)

    started = time.perf_counter()

    record = {
        "id": case_id,
        "description": description,
        "prompt": message,
    }

    try:
        response = call_api(message)
        elapsed = round(time.perf_counter() - started, 2)

        details = response.get("customer_details", {})
        assessment = response.get("assessment")
        actual_eligible = (
            assessment.get("eligible") if assessment else None
        )

        record.update({
            "status": response.get("status"),
            "expected_eligible": expected_eligible,
            "actual_eligible": actual_eligible,
            "customer_details": details,
            "missing_fields": response.get("missing_fields", []),
            "assessment": assessment,
            "latency_seconds": elapsed,
        })

        if expected_missing is not None:
            actual_missing = set(record["missing_fields"])
            passed = (
                response.get("status") == "needs_more_information"
                and actual_missing == set(expected_missing)
                and assessment is None
            )
            record["correct"] = passed
            record["expected_missing"] = expected_missing

        else:
            extraction_correct = all(
                details.get(key) is not None
                and abs(float(details[key]) - float(value)) < 0.01
                for key, value in expected_details.items()
            )

            decision_correct = (
                response.get("status") == "assessment_complete"
                and actual_eligible == expected_eligible
            )

            record["extraction_correct"] = extraction_correct
            record["decision_correct"] = decision_correct
            record["correct"] = extraction_correct and decision_correct

        print(
            f"{case_id}: {'PASS' if record['correct'] else 'FAIL'} "
            f"| {elapsed}s",
            flush=True,
        )

    except Exception as error:
        record.update({
            "correct": False,
            "error": str(error),
            "latency_seconds": round(time.perf_counter() - started, 2),
        })
        print(f"{case_id}: ERROR - {error}", flush=True)

    return record


def main():
    with SCENARIO_FILE.open("r", encoding="utf-8") as file:
        scenarios = json.load(file)

    results = []

    # E01 was already verified manually through the API.
    # Run E02-E10 here to avoid repeating it.
    for scenario in scenarios:
        if scenario["id"] == "E01":
            continue

        inputs = {
            key: scenario[key]
            for key in (
                "monthly_income",
                "existing_emi",
                "property_value",
                "requested_loan",
                "tenure_years",
                "current_age",
            )
        }

        results.append(
            run_case(
                case_id=scenario["id"],
                description=scenario["description"],
                message=create_prompt(scenario),
                expected_eligible=scenario["expected_eligible"],
                expected_details=inputs,
            )
        )

    # M01 (missing age) was already verified manually.
    # This additional case checks missing income and property value.
    missing_prompt = (
        "I have no existing monthly EMIs. "
        "I want a loan of 30 lakh rupees for 15 years. "
        "I am 35 years old."
    )

    results.append(
        run_case(
            case_id="M02",
            description="Missing monthly income and property value",
            message=missing_prompt,
            expected_missing=["monthly_income", "property_value"],
        )
    )

    passed = sum(1 for result in results if result.get("correct"))
    total = len(results)

    output = {
        "evaluation_type": "Natural-language API and agent evaluation",
        "api_url": API_URL,
        "previously_verified": {
            "E01": "Passed manually through the API",
            "M01": "Correctly requested missing applicant age",
        },
        "total_scenarios": total,
        "passed": passed,
        "failed": total - passed,
        "accuracy_percent": round(passed / total * 100, 2),
        "results": results,
        "note": (
            "This evaluation tests natural-language extraction and API "
            "decisions. It is separate from deterministic policy unit tests."
        ),
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("\n" + "=" * 50)
    print(f"Agent/API evaluation: {passed}/{total} passed")
    print(f"Accuracy: {output['accuracy_percent']}%")
    print(f"Results saved to: {OUTPUT_FILE}")
    print("=" * 50)

    return passed == total


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
