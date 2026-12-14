from typing import TypedDict
from agents.executor import (
    validate_python_code,
    save_generated_code,
    save_test_code,
)

class TeamState(TypedDict, total=False):
    requirement: str
    project_plan: str
    architecture: str

    developer_code: str
    developer_filename: str
    developer_explanation: str

    test_code: str
    test_filename: str
    test_cases: list
    test_explanation: str

    review: str
    revision_count: int
    validation_result: str


from langgraph.graph import StateGraph, START, END

from agents.manager import project_manager
from agents.architect import architect_agent
from agents.developer import developer_agent
from agents.tester import tester_agent
from agents.reviewer import reviewer_agent


# Node 1: Project Manager
def manager_node(state: TeamState):
    result = project_manager(state["requirement"])

    return {
        "project_plan": result.model_dump_json(indent=2)
    }


# Node 2: Software Architect
def architect_node(state: TeamState):
    result = architect_agent(
        requirement=state["requirement"],
        project_plan=state["project_plan"]
    )

    return {
        "architecture": result.model_dump_json(indent=2)
    }



def developer_node(state: TeamState):
    revision_count = state.get("revision_count", 0)

    task = """
    Implement a FastAPI user registration endpoint.

    Requirements:
    - Accept email and password.
    - Validate user input.
    - Hash passwords securely.
    - Handle duplicate email addresses.
    - Follow the provided architecture.
    """

    if state.get("review"):
        task += f"""

        PREVIOUS IMPLEMENTATION:
        {state["developer_code"]}

        REVIEWER FEEDBACK:
        {state["review"]}

        Revise the previous implementation.
        Address the reviewer's identified issues.
        Return the complete revised implementation.
        """

    result = developer_agent(
        requirement=state["requirement"],
        architecture=state["architecture"],
        task=task
    )

    # Save the generated Python file.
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



def tester_node(state: TeamState):
    print("\n===== TESTER AGENT STARTED =====")
    task = """
    Generate pytest tests for the user registration
    implementation.

    Include:
    - Successful registration
    - Invalid email
    - Missing password
    - Duplicate email
    - Password validation

    Generate tests based only on implemented functionality.
    """

    result = tester_agent(
        requirement=state["requirement"],
        developer_code=state["developer_code"],
        task=task
    )

    # Save generated test file.
    saved_path = save_test_code(
        result.test_filename,
        result.test_code
    )

    print(f"\nTest file saved: {saved_path}")

    return {
        "test_code": result.test_code,
        "test_filename": result.test_filename,
        "test_cases": result.test_cases,
        "test_explanation": result.explanation
    }

# Node 5: Reviewer
def reviewer_node(state: TeamState):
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


import json


def route_after_review(state: TeamState):
    review_data = json.loads(state["review"])

    status = review_data.get("overall_status", "")

    if (
        status == "CHANGES_REQUESTED"
        and state.get("revision_count", 0) < 2
    ):
        print("\nReviewer requested changes. Sending back to Developer...")
        return "revise"

    print("\nReview finished. Ending workflow.")
    return "finish"
def validator_node(state: TeamState):

    developer_result = validate_python_code(
        state["developer_code"]
    )

    tester_result = validate_python_code(
        state["test_code"]
    )

    validation_report = {
        "developer_code": developer_result,
        "test_code": tester_result,
        "developer_filename": state.get("developer_filename"),
        "test_filename": state.get("test_filename"),
        "files_saved": bool(
            state.get("developer_filename")
            and state.get("test_filename")
        )
    }

    print("\n===== CODE VALIDATION =====")
    print("\nDeveloper Code:")
    print(developer_result)

    print("\nTester Code:")
    print(tester_result)

    print("\nFiles Saved:")
    print(validation_report["files_saved"])

    return {
        "validation_result": json.dumps(
            validation_report,
            indent=2
        )
    }
# Build the graph
builder = StateGraph(TeamState)

builder.add_node("manager", manager_node)
builder.add_node("architect", architect_node)
builder.add_node("developer", developer_node)
builder.add_node("tester", tester_node)
builder.add_node("reviewer", reviewer_node)
builder.add_node("validator", validator_node)


# Define execution order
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


# Compile the workflow
app = builder.compile()

