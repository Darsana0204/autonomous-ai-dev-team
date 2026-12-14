
from pydantic import BaseModel, Field
from local_llm import llm


class CodeOutput(BaseModel):
    filename: str = Field(
        description="Python filename"
    )
    code: str = Field(
        description="Complete Python implementation"
    )
    explanation: str = Field(
        description="Explanation of implementation"
    )


developer_llm = llm.with_structured_output(
    CodeOutput,
    method="json_mode"
)


def developer_agent(
    requirement: str,
    architecture: str,
    task: str
):

    prompt = f"""
    You are a Senior Python Software Developer.

    PROJECT REQUIREMENTS:
    {requirement}

    SOFTWARE ARCHITECTURE:
    {architecture}

    DEVELOPMENT TASK:
    {task}

    Generate a complete Python implementation.

    Return ONLY valid JSON using these exact fields:

    {{
        "filename": "main.py",
        "code": "def example():\\n    return 'Hello'",
        "explanation": "Implementation explanation"
    }}

    RULES:
    - Generate complete executable Python code.
    - Follow the provided architecture.
    - Use appropriate error handling.
    - Write clean, maintainable code.
    - Use exact lowercase JSON field names.
    - Escape newlines and quotation marks correctly.
    - Do not use Markdown code fences.
    - Do not claim the code has been tested.
    """

    return developer_llm.invoke(prompt)
