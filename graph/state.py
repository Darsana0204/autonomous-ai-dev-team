
from typing import TypedDict, List


class TeamState(TypedDict, total=False):
    requirement: str
    project_plan: str
    architecture: str

    developer_code: str
    developer_filename: str
    developer_explanation: str

    test_code: str
    test_filename: str
    test_cases: List[str]
    test_explanation: str

    validation_result: str
    review: str

    revision_count: int
