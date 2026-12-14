
from pydantic import BaseModel, Field
from typing import List

from local_llm import llm


class ProjectPlan(BaseModel):
    project_name: str
    description: str
    tasks: List[str] = Field(
        description="Development tasks identified by the AI"
    )
    required_agents: List[str] = Field(
        description="Agents needed for the project"
    )



manager_llm = llm.with_structured_output(
    ProjectPlan,
    method="json_mode"
)


def project_manager(requirement: str):

    prompt = f"""
    You are an expert AI software project manager.

    Analyze these software requirements:

    {requirement}

    Return ONLY a valid JSON object.

    The JSON MUST use these exact lowercase field names:

    {{
        "project_name": "Project name",
        "description": "Project description",
        "tasks": [
            "Task 1",
            "Task 2"
        ],
        "required_agents": [
            "Architect",
            "Developer",
            "Tester",
            "Reviewer"
        ]
    }}

    IMPORTANT:
    - Use exact field names.
    - Do not use spaces in field names.
    - Do not use Markdown code fences.
    - Include every required field.
    - Return valid JSON only.
    """

    return manager_llm.invoke(prompt)
