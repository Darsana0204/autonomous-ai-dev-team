
import ast
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

GENERATED_DIR = PROJECT_ROOT / "generated"
GENERATED_TEST_DIR = PROJECT_ROOT / "generated_tests"

GENERATED_DIR.mkdir(exist_ok=True)
GENERATED_TEST_DIR.mkdir(exist_ok=True)

# Make generated an importable Python package.
(GENERATED_DIR / "__init__.py").touch(exist_ok=True)


def validate_python_code(code: str) -> dict:
    """Check Python syntax without executing the code."""
    try:
        ast.parse(code)
        return {"valid": True, "error": None}
    except SyntaxError as exc:
        return {
            "valid": False,
            "error": (
                f"{exc.msg} at line {exc.lineno}, "
                f"column {exc.offset}"
            )
        }


def validate_or_raise(code: str):
    """Validate generated code and return its result."""

    result = validate_python_code(code)

    if not result["valid"]:
        raise ValueError(
            f"Generated Python code is invalid: "
            f"{result['error']}"
        )

    return result


def _save_python_file(
    directory: Path,
    filename: str,
    code: str,
    required_prefix: str = ""
):
    """Save Python files safely inside an approved directory."""

    if (
        not filename
        or Path(filename).name != filename
        or filename in {".", ".."}
        or "/" in filename
        or "\\" in filename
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
    return _save_python_file(
        GENERATED_DIR,
        filename,
        code
    )


def save_test_code(filename: str, code: str):
    return _save_python_file(
        GENERATED_TEST_DIR,
        filename,
        code,
        required_prefix="test_"
    )


def run_pytest():
    """
    Run only AI-generated tests.

    Generated Python code is executable and should be
    tested in an isolated environment before production use.
    """
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(GENERATED_TEST_DIR),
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
