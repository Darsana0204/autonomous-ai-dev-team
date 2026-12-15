
from typing import List
import ast

from pydantic import BaseModel, Field
from local_llm import llm


class TestOutput(BaseModel):
    test_filename: str = "test_generated_app.py"
    test_code: str = Field(
        description="Complete pytest test code containing actual HTTP tests"
    )
    test_cases: List[str] = Field(default_factory=list)
    explanation: str = "Generated integration tests"


tester_llm = llm.with_structured_output(
    TestOutput,
    method="json_mode"
)


def tester_agent(
    requirement: str,
    developer_code: str,
    task: str
) -> TestOutput:

    developer_code = developer_code[:10000]

    prompt = f"""
You are an experienced Python QA engineer.

Generate a SHORT pytest test file for the supplied application.

PROJECT REQUIREMENTS:
{requirement}

APPLICATION CODE:
{developer_code}

TASK:
{task}

STRICT RULES:

1. Generate ONLY pytest test code in the test_code field.
2. Never copy application implementation code into the test file.
3. Do not define SQLAlchemy models.
4. Do not recreate the application database.
5. Do not define FastAPI routes.
6. Import the application using:
   from generated.main import app
7. Import TestClient using:
   from fastapi.testclient import TestClient
8. Create a TestClient for the application.
9. Test only HTTP endpoints that actually exist in the supplied code.
10. Include meaningful assertions about status codes and response data.
11. Never invent endpoints.
12. Never generate placeholder tests.
13. Keep the test file concise, preferably under 100 lines.
14. Do not assume authentication, database functionality, or routes
    unless they are present in the application code.
15. If no usable HTTP endpoints exist, test only verifiable behavior.
16. Include descriptions of generated test cases.
17. The test filename MUST be test_generated_app.py.
18. Use pytest fixtures where appropriate.
19. Use TestClient as a context manager when startup events are required.
20. Return all four required fields.

Return valid JSON with exactly these fields:

{{
    "test_filename": "test_generated_app.py",
    "test_code": "complete Python pytest code",
    "test_cases": ["description of test 1"],
    "explanation": "what the tests verify"
}}

Do not include Markdown fences around the JSON.
"""

    try:
        result = tester_llm.invoke(prompt)

        if not isinstance(result, TestOutput):
            result = TestOutput.model_validate(result)

        if not result.test_code.strip():
            raise ValueError(
                "Tester generated empty test code."
            )

        if result.test_filename != "test_generated_app.py":
            raise ValueError(
                "Tester must generate the filename test_generated_app.py."
            )

        ast.parse(result.test_code)

        if "def test_" not in result.test_code:
            raise ValueError(
                "Generated code does not contain pytest test functions."
            )

        print("\n[TESTER] Test generation completed successfully.")
        print("[TESTER] Generated file:", result.test_filename)
        print("[TESTER] Test cases:", result.test_cases)

        return result

    except Exception as exc:
        raise RuntimeError(
            f"Tester agent failed to generate valid tests: {exc}"
        ) from exc
