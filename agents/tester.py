
from pydantic import BaseModel, Field
from typing import List

from local_llm import llm


class TestOutput(BaseModel):
    test_filename: str
    test_code: str
    test_cases: List[str]
    explanation: str


tester_llm = llm.with_structured_output(
    TestOutput,
    method="json_mode"
)


def tester_agent(
    requirement: str,
    developer_code: str,
    task: str
):

    prompt = f"""
    You are an expert Python QA Engineer.

    PROJECT REQUIREMENTS:
    {requirement}

    DEVELOPER IMPLEMENTATION:
    {developer_code}

    TESTING TASK:
    {task}

    Generate complete pytest test cases.

    Return ONLY valid JSON with these exact fields:

    {{
        "test_filename": "test_main.py",
        "test_code": "def test_example():\\n    assert 1 + 1 == 2",
        "test_cases": [
            "Test successful operation",
            "Test invalid input"
        ],
        "explanation": "Explanation of test coverage"
    }}

    RULES:
    - Generate executable pytest code.
    - Test actual implemented functionality.
    - Include positive and negative cases.
    - Include edge cases where appropriate.
    - Do not invent unimplemented endpoints.
    - Use exact lowercase field names.
    - Escape newlines and quotation marks correctly.
    - Do not use Markdown code fences.
    """

    return tester_llm.invoke(prompt)
