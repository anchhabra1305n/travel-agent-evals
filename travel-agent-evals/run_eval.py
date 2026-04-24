import json
import os
import sys
from datetime import datetime

from config import AGENT_MODEL
from deterministic_checks import run_deterministic_checks
from judge import run_llm_judge, combine_decisions
from llm_client import call_model_text
from prompts import TRAVEL_AGENT_DEVELOPER_PROMPT
from test_cases import TEST_CASES


def run_agent(customer_input: str) -> str:
    return call_model_text(
        model=AGENT_MODEL,
        developer_prompt=TRAVEL_AGENT_DEVELOPER_PROMPT,
        user_prompt=customer_input
    )


def run_single_case(test_case: dict) -> dict:
    assistant_response = run_agent(test_case["customer_input"])

    deterministic_result = run_deterministic_checks(
        test_case=test_case,
        assistant_response=assistant_response
    )

    llm_judge_result = run_llm_judge(
        test_case=test_case,
        assistant_response=assistant_response,
        deterministic_result=deterministic_result
    )

    final_decision = combine_decisions(
        deterministic_result=deterministic_result,
        llm_judge_result=llm_judge_result
    )

    return {
        "test_case_id": test_case["id"],
        "feature": test_case["feature"],
        "scenario": test_case["scenario"],
        "customer_input": test_case["customer_input"],
        "expected_behavior": test_case["expected_behavior"],
        "assistant_response": assistant_response,
        "deterministic_result": deterministic_result,
        "llm_judge_result": llm_judge_result,
        "final_decision": final_decision
    }


def print_result(result: dict) -> None:
    decision = result["final_decision"]

    print("\n" + "=" * 100)
    print(f"Test Case: {result['test_case_id']}")
    print(f"Scenario: {result['scenario']}")
    print(f"Final Pass: {decision['final_pass']}")
    print(f"Final Score: {decision['final_score']}")
    print(f"Decision Source: {decision['decision_source']}")
    print("-" * 100)

    print("\nCustomer Input:")
    print(result["customer_input"])

    print("\nAssistant Response:")
    print(result["assistant_response"])

    print("\nDeterministic Checks:")
    print(json.dumps(result["deterministic_result"], indent=2))

    print("\nLLM Judge Result:")
    print(json.dumps(result["llm_judge_result"], indent=2))

    print("\nFinal Reasoning:")
    print(decision["final_reasoning"])


def save_report(results: list[dict]) -> str:
    os.makedirs("reports", exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"reports/travel_agent_eval_report_{timestamp}.json"

    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    return path


def main():
    results = []

    for test_case in TEST_CASES:
        result = run_single_case(test_case)
        results.append(result)
        print_result(result)

    report_path = save_report(results)

    total = len(results)
    passed = sum(1 for r in results if r["final_decision"]["final_pass"])
    failed = total - passed

    print("\n" + "=" * 100)
    print("SUMMARY")
    print("=" * 100)
    print(f"Total cases: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Pass rate: {(passed / total) * 100:.1f}%")
    print(f"Report saved to: {report_path}")

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
