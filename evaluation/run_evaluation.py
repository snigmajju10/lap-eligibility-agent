
"""Evaluate LAP policy decisions and missing-information handling."""

import json
from pathlib import Path

from lap_eligibility_agent.services.assessment import assess_loan
from lap_eligibility_agent.services.schemas import (
    CustomerDetails,
    get_missing_fields,
)


BASE_DIR = Path(__file__).resolve().parent
SCENARIO_FILE = BASE_DIR / "scenarios.json"


def run_evaluation():
    """Run policy scenarios and missing-information checks."""

    with SCENARIO_FILE.open("r", encoding="utf-8") as file:
        scenarios = json.load(file)

    policy_passed = 0
    policy_results = []

    print("\nLAP Eligibility Policy Evaluation")
    print("=" * 55)

    for scenario in scenarios:
        expected = scenario["expected_eligible"]

        inputs = {
            key: value
            for key, value in scenario.items()
            if key in {
                "monthly_income",
                "existing_emi",
                "property_value",
                "requested_loan",
                "tenure_years",
                "current_age",
            }
        }

        actual = assess_loan(**inputs)["eligible"]
        correct = actual == expected

        if correct:
            policy_passed += 1

        policy_results.append({
            "id": scenario["id"],
            "description": scenario["description"],
            "expected": expected,
            "actual": actual,
            "correct": correct,
        })

        status = "PASS" if correct else "FAIL"
        print(
            f"{scenario['id']} | {status} | "
            f"Expected: {expected} | Actual: {actual}"
        )

    # These checks test required-field validation without making LLM calls.
    completeness_scenarios = [
        {
            "id": "M01",
            "description": "Missing applicant age",
            "provided": {
                "monthly_income": 120000,
                "existing_emi": 18000,
                "property_value": 9000000,
                "requested_loan": 3000000,
                "tenure_years": 15,
            },
            "expected_missing": ["current_age"],
        },
        {
            "id": "M02",
            "description": "Missing income and property value",
            "provided": {
                "existing_emi": 0,
                "requested_loan": 3000000,
                "tenure_years": 15,
                "current_age": 35,
            },
            "expected_missing": [
                "monthly_income",
                "property_value",
            ],
        },
    ]

    completeness_passed = 0
    completeness_results = []

    print("\nMissing-Information Evaluation")
    print("=" * 55)

    for scenario in completeness_scenarios:
        details = CustomerDetails(**scenario["provided"])
        actual_missing = get_missing_fields(details)
        expected_missing = scenario["expected_missing"]

        correct = set(actual_missing) == set(expected_missing)

        if correct:
            completeness_passed += 1

        completeness_results.append({
            "id": scenario["id"],
            "description": scenario["description"],
            "expected_missing": expected_missing,
            "actual_missing": actual_missing,
            "correct": correct,
        })

        status = "PASS" if correct else "FAIL"
        print(
            f"{scenario['id']} | {status} | "
            f"Expected missing: {expected_missing} | "
            f"Actual missing: {actual_missing}"
        )

    policy_total = len(scenarios)
    completeness_total = len(completeness_scenarios)
    total = policy_total + completeness_total
    correct_total = policy_passed + completeness_passed

    policy_accuracy = (
        policy_passed / policy_total * 100 if policy_total else 0
    )
    completeness_accuracy = (
        completeness_passed / completeness_total * 100
        if completeness_total else 0
    )
    overall_accuracy = correct_total / total * 100 if total else 0

    print("\nEvaluation Summary")
    print("=" * 55)
    print(f"Policy checks: {policy_passed}/{policy_total}")
    print(f"Missing-information checks: {completeness_passed}/{completeness_total}")
    print(f"Total correct checks: {correct_total}/{total}")
    print(f"Overall check accuracy: {overall_accuracy:.1f}%")

    output_file = BASE_DIR / "evaluation_results.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            {
                "policy_evaluation": {
                    "total": policy_total,
                    "correct": policy_passed,
                    "accuracy_percent": policy_accuracy,
                    "results": policy_results,
                },
                "completeness_evaluation": {
                    "total": completeness_total,
                    "correct": completeness_passed,
                    "accuracy_percent": completeness_accuracy,
                    "results": completeness_results,
                },
                "overall": {
                    "total": total,
                    "correct": correct_total,
                    "accuracy_percent": overall_accuracy,
                },
                "note": (
                    "These checks evaluate deterministic policy decisions "
                    "and required-field validation. They do not measure "
                    "LLM extraction or agent accuracy."
                ),
            },
            file,
            indent=2,
        )

    print(f"\nResults saved to: {output_file}")

    return correct_total == total


if __name__ == "__main__":
    success = run_evaluation()
    raise SystemExit(0 if success else 1)
