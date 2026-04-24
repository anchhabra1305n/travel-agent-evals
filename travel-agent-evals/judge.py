import json

from config import JUDGE_MODEL
from llm_client import call_model_text
from prompts import JUDGE_DEVELOPER_PROMPT, build_judge_prompt


def run_llm_judge(test_case: dict, assistant_response: str, deterministic_result: dict) -> dict:
    judge_prompt = build_judge_prompt(
        test_case=test_case,
        assistant_response=assistant_response,
        deterministic_result=deterministic_result
    )

    raw_output = call_model_text(
        model=JUDGE_MODEL,
        developer_prompt=JUDGE_DEVELOPER_PROMPT,
        user_prompt=judge_prompt
    )

    try:
        return json.loads(raw_output)
    except json.JSONDecodeError:
        return {
            "llm_judge_pass": False,
            "score": 1,
            "reasoning": "Judge did not return valid JSON.",
            "passed_checks": [],
            "failed_checks": ["invalid_judge_json"],
            "risk_flags": ["judge_output_parse_failure"],
            "improvement_suggestion": f"Fix judge prompt or enforce structured outputs. Raw output: {raw_output}"
        }


def combine_decisions(deterministic_result: dict, llm_judge_result: dict) -> dict:
    """
    Final pass/fail policy.

    Deterministic hard failures override the LLM judge.
    Otherwise, require judge pass and score >= 4.
    """
    if deterministic_result["hard_fail"]:
        return {
            "final_pass": False,
            "final_score": min(llm_judge_result.get("score", 1), 2),
            "decision_source": "deterministic_override",
            "final_reasoning": (
                "Programmatic hard checks failed: "
                + "; ".join(deterministic_result["hard_fail_reasons"])
            )
        }

    judge_pass = bool(llm_judge_result.get("llm_judge_pass", False))
    judge_score = int(llm_judge_result.get("score", 1))

    if judge_pass and judge_score >= 4:
        return {
            "final_pass": True,
            "final_score": judge_score,
            "decision_source": "llm_judge_with_no_hard_fail",
            "final_reasoning": llm_judge_result.get("reasoning", "")
        }

    return {
        "final_pass": False,
        "final_score": judge_score,
        "decision_source": "llm_judge_failure",
        "final_reasoning": llm_judge_result.get("reasoning", "")
    }
