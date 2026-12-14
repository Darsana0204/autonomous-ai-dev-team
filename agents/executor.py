import ast
import subprocess
import sys
from pathlib import Path


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent

GENERATED_DIR = PROJECT_ROOT / "generated"
TEST_DIR = PROJECT_ROOT / "tests"

GENERATED_DIR.mkdir(exist_ok=True)
TEST_DIR.mkdir(exist_ok=True)


def validate_python_code(code: str) -> dict:
    """
    Validate Python syntax without executing the code.
    """
    try:
        ast.parse(code)

        return {
            "valid": True,
            "error": None
        }

    except SyntaxError as exc:
        return {
            "valid": False,
            "error": (
                f"{exc.msg} at line {exc.lineno}, "
                f"column {exc.offset}"
            )
        }


def _save_python_file(
    directory: Path,
    filename: str,
    code: str,
    required_prefix: str = ""
):
    """
    Safely save Python files inside an approved directory.
    """

    if (
        not filename
        or Path(filename).name != filename
        or "/" in filename
        or "\\" in filename
        or filename in {".", ".."}
    ):
        raise ValueError("Invalid filename.")

    if not filename.endswith(".py"):
        raise ValueError("Only Python files are allowed.")

    if required_prefix and not filename.startswith(required_prefix):
        raise ValueError(
            f"Filename must start with '{required_prefix}'."
        )

    validation = validate_python_code(code)

    if not validation["valid"]:
        raise ValueError(
            f"Invalid Python code: {validation['error']}"
        )

    file_path = directory / filename

    file_path.write_text(code, encoding="utf-8")

    return str(file_path)


def save_generated_code(filename: str, code: str):
    """
    Save generated application code.
    """
    return _save_python_file(
        GENERATED_DIR,
        filename,
        code
    )


def save_test_code(filename: str, code: str):
    """
    Save generated pytest files.
    """
    return _save_python_file(
        TEST_DIR,
        filename,
        code,
        required_prefix="test_"
    )


def run_pytest():
    """
    Execute pytest against the project test directory.

    WARNING:
    Pytest executes Python code. Use an isolated
    environment for untrusted generated tests.
    """

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(TEST_DIR),
                "-q"
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60
        )

        return {
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "passed": result.returncode == 0
        }

    except subprocess.TimeoutExpired as exc:
        return {
            "return_code": 124,
            "stdout": exc.stdout or "",
            "stderr": "Pytest execution timed out after 60 seconds.",
            "passed": False
        }

    except OSError as exc:
        return {
            "return_code": 1,
            "stdout": "",
            "stderr": str(exc),
            "passed": False
        }
