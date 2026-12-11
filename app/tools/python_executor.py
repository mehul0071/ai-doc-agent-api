import ast
import json
import subprocess
import tempfile
from typing import Set


BLOCKED_MODULES: Set[str] = {
    # here we will mention blocked modules for code safety like os , sys , socket
}

BLOCKED_CALLS: Set[str] = {
    # here will mention blocked calls for code safety likw open, eval , import etc
}

MAX_OUTPUT_CHARS = 4000

def _validate_code_safety(code: str) -> str | None:
    try: 
        tree = ast.parse(code)
    except SyntaxError as exc:
        return f"Syntax error: {exc}"

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in BLOCKED_MODULES:
                    return f"blocked import: '{root_mod} is not allowed'"

        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_mod = node.module.split(".")[0]
                if root_mod in BLOCKED_MODULES:
                    return f"blocked import: '{root_mod}' is not allowed"

        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BLOCKED_CALLS:
                return f"Blocked call: '{node.func.id}()' is not allowed."

        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("__") and node.attr.endswith("__"):
                return f"Blocked attribute access: '{node.attr}' is not allowed"

    return None


def execute_python(code: str) -> str:
    if not code or not code.strip():
        return json.dumps({"stdout": "", "stderr": "error empty snippet"})

    safety_error = _validate_code_safety(code)
    if safety_error:
        return json.dumps({"stdout": "", "stderr": safety_error})

    # with tempfile.TemporaryDirectory as tmpdir:
        # code of processing python file and implementation of timeout will be here

