import time

from app.agent.llm_client import select_tool_with_llm
from app.evals.tool_selection_cases import TOOL_SELECTION_EVAL_CASES


SECONDS_BETWEEN_CASES = 13


def _expected_arguments_match(
    actual_arguments: dict,
    expected_arguments: dict,
) -> tuple[bool, list[str]]:
    """
    Check that expected arguments are present in actual arguments.

    We allow the LLM to return extra arguments like today or days.
    """
    errors = []

    for key, expected_value in expected_arguments.items():
        actual_value = actual_arguments.get(key)

        if actual_value != expected_value:
            errors.append(
                f"Expected argument {key}={expected_value}, got {actual_value}"
            )

    return len(errors) == 0, errors


def _run_single_case(case: dict) -> dict:
    """
    Run one evaluation case.

    Status meanings:
    - PASS: model answered and selected the expected tool/arguments
    - FAIL: model answered but selected the wrong tool/arguments
    - ERROR: evaluation could not run because of API/quota/parsing/etc.
    """
    try:
        selection = select_tool_with_llm(
            user_message=case["message"],
            today=case["today"],
        )

        llm_error = selection.get("llm_error")

        if llm_error:
            # select_tool_with_llm catches its own exceptions and reports
            # them via llm_error instead of raising, so a failed call
            # (rate limit, bad key, network) must be classified as ERROR
            # here too -- otherwise it silently looks like the LLM chose
            # "unknown" on purpose, which is a wrong decision, not a
            # technical failure.
            return {
                "name": case["name"],
                "message": case["message"],
                "expected_tool": case["expected_tool"],
                "actual_tool": None,
                "expected_arguments": case["expected_arguments"],
                "actual_arguments": {},
                "status": "ERROR",
                "passed": False,
                "errors": [f"LLM call failed: {llm_error}"],
            }

        actual_tool = selection.get("tool_name")
        actual_arguments = selection.get("arguments", {})

        if not isinstance(actual_arguments, dict):
            actual_arguments = {}

        tool_ok = actual_tool == case["expected_tool"]

        args_ok, argument_errors = _expected_arguments_match(
            actual_arguments=actual_arguments,
            expected_arguments=case["expected_arguments"],
        )

        passed = tool_ok and args_ok

        errors = []

        if not tool_ok:
            errors.append(
                f"Expected tool {case['expected_tool']}, got {actual_tool}"
            )

        errors.extend(argument_errors)

        return {
            "name": case["name"],
            "message": case["message"],
            "expected_tool": case["expected_tool"],
            "actual_tool": actual_tool,
            "expected_arguments": case["expected_arguments"],
            "actual_arguments": actual_arguments,
            "status": "PASS" if passed else "FAIL",
            "passed": passed,
            "errors": errors,
        }

    except Exception as exc:
        return {
            "name": case["name"],
            "message": case["message"],
            "expected_tool": case["expected_tool"],
            "actual_tool": None,
            "expected_arguments": case["expected_arguments"],
            "actual_arguments": {},
            "status": "ERROR",
            "passed": False,
            "errors": [f"Evaluation error: {exc}"],
        }


def run_eval() -> dict:
    """
    Run tool selection evaluation cases.

    This checks whether the LLM selects the expected tool and expected key arguments.
    """
    results = []

    for index, case in enumerate(TOOL_SELECTION_EVAL_CASES):
        if index > 0:
            time.sleep(SECONDS_BETWEEN_CASES)

        result = _run_single_case(case)
        results.append(result)

    passed_count = sum(1 for result in results if result["status"] == "PASS")
    failed_count = sum(1 for result in results if result["status"] == "FAIL")
    error_count = sum(1 for result in results if result["status"] == "ERROR")
    total_count = len(results)

    executed_count = passed_count + failed_count
    accuracy = passed_count / executed_count if executed_count else 0

    return {
        "passed": passed_count,
        "failed": failed_count,
        "errors": error_count,
        "total": total_count,
        "executed": executed_count,
        "accuracy": accuracy,
        "results": results,
    }


def print_eval_report(report: dict) -> None:
    """
    Print a readable CLI report.
    """
    print()
    print("=== Tool Selection Eval Report ===")
    print(f"Passed: {report['passed']}/{report['executed']} executed")
    print(f"Failed: {report['failed']}/{report['executed']} executed")
    print(f"Errors: {report['errors']}/{report['total']} total")
    print(f"Accuracy on executed cases: {report['accuracy'] * 100:.1f}%")
    print()

    for result in report["results"]:
        status = result["status"]

        print(f"[{status}] {result['name']}")
        print(f"  Message: {result['message']}")
        print(f"  Expected tool: {result['expected_tool']}")
        print(f"  Actual tool:   {result['actual_tool']}")

        if result["expected_arguments"]:
            print(f"  Expected args: {result['expected_arguments']}")
            print(f"  Actual args:   {result['actual_arguments']}")

        if result["errors"]:
            print("  Errors:")
            for error in result["errors"]:
                print(f"   - {error}")

        print()


if __name__ == "__main__":
    eval_report = run_eval()
    print_eval_report(eval_report)