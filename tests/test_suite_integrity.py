"""Prevent placeholder functions from inflating the pass count."""

import ast
from pathlib import Path


def test_no_empty_tests():
    empty = []
    for path in Path("tests").rglob("test_*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef)
            ) and node.name.startswith("test_"):
                if all(
                    isinstance(line, ast.Pass)
                    or (
                        isinstance(line, ast.Expr)
                        and isinstance(line.value, ast.Constant)
                    )
                    for line in node.body
                ):
                    empty.append(f"{path}:{node.name}")
    assert not empty, empty


def test_application_modules_import():
    from importlib import import_module

    for path in Path("app").rglob("*.py"):
        import_module(".".join(path.with_suffix("").parts))
    import_module("tests.agents.clients")
