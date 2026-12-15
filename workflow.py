
import json

from langgraph.graph import StateGraph, START, END

from agents.manager import project_manager
from agents.architect import architect_agent
from agents.developer import developer_agent
from agents.tester import tester_agent
from agents.executor import (
    save_generated_code,
    save_test_code,
    validate_python_code,
    run_pytest,
)
from agents.reviewer import reviewer_agent
from graph.state import TeamState


# --------------------------------------------------
# 1. PROJECT MANAGER
# --------------------------------------------------

def manager_node(state: TeamState):
    print("\n[1/6] Manager agent started...")

    result = project_manager(state["requirement"])

    print("[1/6] Manager agent completed.")

    return {
        "project_plan": result.model_dump_json(indent=2)
    }


# --------------------------------------------------
# 2. SOFTWARE ARCHITECT
# --------------------------------------------------

def architect_node(state: TeamState):
    print("\n[2/6] Architect agent started...")
    result = architect_agent(
        requirement=state["requirement"],
        project_plan=state["project_plan"]
    )

    return {
        "architecture": result.model_dump_json(indent=2)
    }


# --------------------------------------------------
# 3. DEVELOPER
# --------------------------------------------------

def developer_node(state: TeamState):
    print("\n[3/6] Developer agent started...")
    revision_count = state.get("revision_count", 0)

    task = """
    Implement the project described in the requirements
    and architecture.

    Produce a complete, executable Python implementation
    in a single file named main.py.

    Follow the architecture and cover the requested
    functionality as completely as possible.

    Include appropriate input validation, error handling,
    and security practices.

    Do not claim that the implementation has been tested.
    """

    if state.get("review"):
        task += f"""

        PREVIOUS IMPLEMENTATION:
        {state.get("developer_code", "")}

        PREVIOUS TEST AND VALIDATION RESULTS:
        {state.get("validation_result", "Not available")}

        REVIEWER FEEDBACK:
        {state["review"]}

        Revise the implementation.

        Address failed tests, validation errors,
        reviewer issues, and security concerns.

        Return the complete revised implementation.
        """

    result = developer_agent(
        requirement=state["requirement"],
        architecture=state["architecture"],
        task=task
    )

    if result.filename != "main.py":
        raise ValueError(
            "Developer agent must generate a file named main.py. "
            f"Received: {result.filename}"
        )

    saved_path = save_generated_code(
        result.filename,
        result.code
    )

    print(f"\nGenerated code saved: {saved_path}")

    return {
        "developer_code": result.code,
        "developer_filename": result.filename,
        "developer_explanation": result.explanation,
        "revision_count": revision_count + 1
    }


# --------------------------------------------------
# 4. TESTER
# --------------------------------------------------


def tester_node(state: TeamState):
    print("\n[4/6] Tester agent started...")

    result = tester_agent(
        requirement=state["requirement"],
        developer_code=state["developer_code"],
        task="""
        Generate real integration tests for the implemented FastAPI endpoints.

        Test registration, authentication, and other endpoints only
        when they actually exist in the application.

        Do not copy application code.
        Do not generate placeholder tests.
        """
    )

    saved_path = save_test_code(
        result.test_filename,
        result.test_code
    )

    return {
        "test_filename": result.test_filename,
        "test_code": result.test_code,
        "test_cases": result.test_cases,
        "test_explanation": result.explanation,
    }


# --------------------------------------------------
# 5. VALIDATOR AND TEST RUNNER
# --------------------------------------------------

def validator_node(state: TeamState):
    print("\n[5/6] Validator started...")
    print("\n===== CODE VALIDATION =====")

    developer_result = validate_python_code(
        state["developer_code"]
    )

    tester_result = validate_python_code(
        state["test_code"]
    )

    # Run pytest only when both files have valid syntax.
    if (
        developer_result["valid"]
        and tester_result["valid"]
    ):
        pytest_result = run_pytest()
    else:
        pytest_result = {
            "return_code": 1,
            "stdout": "",
            "stderr": "Pytest skipped because Python syntax validation failed.",
            "passed": False
        }

    validation_report = {
        "developer_code": developer_result,
        "test_code": tester_result,
        "pytest": pytest_result,
        "developer_filename": state.get("developer_filename"),
        "test_filename": state.get("test_filename"),
        "files_saved": bool(
            state.get("developer_filename")
            and state.get("test_filename")
        )
    }

    print("\nDeveloper syntax:")
    print(developer_result)

    print("\nTest syntax:")
    print(tester_result)

    print("\nPytest results:")
    print(pytest_result)

    return {
        "validation_result": json.dumps(
            validation_report,
            indent=2
        )
    }


# --------------------------------------------------
# 6. CODE REVIEWER
# --------------------------------------------------

def reviewer_node(state: TeamState):
    print("\n[6/6] Reviewer agent started...")
    result = reviewer_agent(
        requirement=state["requirement"],
        architecture=state["architecture"],
        developer_code=state["developer_code"],
        test_code=state["test_code"],
        validation_result=state.get(
            "validation_result",
            "Not performed"
        )
    )

    return {
        "review": result.model_dump_json(indent=2)
    }


# --------------------------------------------------
# 7. REVIEW ROUTER
# --------------------------------------------------

def route_after_review(state: TeamState):
    review_data = json.loads(state["review"])

    validation_data = json.loads(
        state.get("validation_result", "{}")
    )

    pytest_data = validation_data.get("pytest", {})

    tests_passed = pytest_data.get("passed", False)

    status = review_data.get("overall_status", "")

    revision_count = state.get("revision_count", 0)

    needs_revision = (
        status == "CHANGES_REQUESTED"
        or not tests_passed
    )

    if needs_revision and revision_count < 2:
        print(
            "\nRevision required. "
            "Returning to Developer..."
        )
        return "revise"

    if not tests_passed:
        print(
            "\nTests still failing after the allowed "
            "development attempts."
        )
    else:
        print("\nReview finished.")

    return "finish"


# --------------------------------------------------
# 8. BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

builder = StateGraph(TeamState)

builder.add_node("manager", manager_node)
builder.add_node("architect", architect_node)
builder.add_node("developer", developer_node)
builder.add_node("tester", tester_node)
builder.add_node("validator", validator_node)
builder.add_node("reviewer", reviewer_node)

builder.add_edge(START, "manager")
builder.add_edge("manager", "architect")
builder.add_edge("architect", "developer")
builder.add_edge("developer", "tester")
builder.add_edge("tester", "validator")
builder.add_edge("validator", "reviewer")

builder.add_conditional_edges(
    "reviewer",
    route_after_review,
    {
        "revise": "developer",
        "finish": END
    }
)

app = builder.compile()
