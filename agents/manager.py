
from typing import List

from pydantic import BaseModel, Field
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


def project_manager(requirement: str) -> ProjectPlan:

    prompt = f"""
You are an expert AI software project manager.

Analyze these software requirements:

{requirement}

Create a project plan.

Return these exact fields:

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

Return valid JSON only.
Do not use Markdown code fences.
"""

    return manager_llm.invoke(prompt)


# Compatibility alias for workflow imports.
manager_agent = project_manager
