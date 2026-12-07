
"""Run the LAP policy evaluation dataset."""

import json
from pathlib import Path

from lap_eligibility_agent.services.assessment import assess_loan


BASE_DIR = Path(__file__).resolve().parent
SCENARIO_FILE = BASE_DIR / "scenarios.json"


def run_evaluation():
    """Evaluate all scenarios and report prediction accuracy."""

    with SCENARIO_FILE.open("r", encoding="utf-8") as file:
        scenarios = json.load(file)

    passed = 0
    results = []

    print("\nLAP Eligibility Evaluation")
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
            passed += 1

        results.append({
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

    total = len(scenarios)
    accuracy = (passed / total) * 100 if total else 0

    print("=" * 55)
    print(f"Correct predictions: {passed}/{total}")
    print(f"Accuracy: {accuracy:.1f}%")

    output_file = BASE_DIR / "evaluation_results.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            {
                "total": total,
                "correct": passed,
                "accuracy_percent": accuracy,
                "results": results,
            },
            file,
            indent=2,
        )

    print(f"Results saved to: {output_file}")

    return passed == total


if __name__ == "__main__":
    success = run_evaluation()
    raise SystemExit(0 if success else 1)
