
from pydantic import BaseModel, Field
from typing import List

from local_llm import llm


class CodeReview(BaseModel):
    overall_status: str
    code_quality_score: int
    strengths: List[str]
    issues: List[str]
    security_concerns: List[str]
    recommendations: List[str]
    final_feedback: str


reviewer_llm = llm.with_structured_output(
    CodeReview,
    method="json_mode"
)


def reviewer_agent(
    requirement: str,
    architecture: str,
    developer_code: str,
    test_code: str,
    validation_result: str = "Not provided"
):

    prompt = f"""
    You are a Senior AI Software Code Reviewer.

    PROJECT REQUIREMENTS:
    {requirement}

    ARCHITECTURE:
    {architecture}

    DEVELOPER CODE:
    {developer_code}

    TEST CODE:
    {test_code}

    VALIDATION RESULT:
    {validation_result}

    Review the implementation carefully.

    Return ONLY valid JSON with these exact fields:

    {{
        "overall_status": "APPROVED",
        "code_quality_score": 85,
        "strengths": ["Clear implementation"],
        "issues": [],
        "security_concerns": [],
        "recommendations": ["Add more edge case tests"],
        "final_feedback": "Review summary"
    }}

    RULES:
    - Evaluate code quality, correctness and security.
    - Compare implementation against requirements.
    - Evaluate whether tests cover actual functionality.
    - Use APPROVED or CHANGES_REQUESTED for overall_status.
    - Score code quality from 0 to 100.
    - Do not automatically approve code.
    - Make decisions based on your own analysis.
    - Use exact lowercase JSON field names.
    - Return valid JSON only.
    """

    return reviewer_llm.invoke(prompt)
