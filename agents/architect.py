
from pydantic import BaseModel, Field
from typing import List

from local_llm import llm


class ArchitectureDesign(BaseModel):
    technology_stack: List[str]
    database_schema: List[str]
    api_endpoints: List[str]
    folder_structure: List[str]
    security_requirements: List[str]
    design_decisions: List[str]


architect_llm = llm.with_structured_output(
    ArchitectureDesign,
    method="json_mode"
)


def architect_agent(requirement: str, project_plan: str):

    prompt = f"""
    You are a Senior Software Architect.

    PROJECT REQUIREMENTS:
    {requirement}

    PROJECT PLAN:
    {project_plan}

    Design a complete software architecture.

    Return ONLY valid JSON using these exact fields:

    {{
        "technology_stack": [
            "Python",
            "FastAPI"
        ],
        "database_schema": [
            "Users table"
        ],
        "api_endpoints": [
            "POST /users"
        ],
        "folder_structure": [
            "app/",
            "tests/"
        ],
        "security_requirements": [
            "Password hashing",
            "Input validation"
        ],
        "design_decisions": [
            "Use modular architecture"
        ]
    }}

    Rules:
    - Include all six fields.
    - Every field must contain a list of strings.
    - Use exact lowercase field names.
    - Do not use Markdown.
    - Return valid JSON only.
    """

    return architect_llm.invoke(prompt)
