from __future__ import annotations

import re
from typing import Any, Dict, List

from app.engine.models import Graph, Node
from app.engine.registry import register_tool
from app.engine.storage import graph_store


@register_tool("extract_functions_tool")
def extract_functions_tool(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """Very naive function extraction: looks for 'def ' at line starts."""

    code: str = state.get("code", "")
    lines = code.splitlines()

    functions: List[Dict[str, Any]] = []
    current_func: Dict[str, Any] | None = None

    func_def_pattern = re.compile(r"^\s*def\s+(\w+)\s*\(")

    for line in lines:
        match = func_def_pattern.match(line)
        if match:
            if current_func:
                functions.append(current_func)
            current_func = {"name": match.group(1), "lines": [line]}
        elif current_func is not None:
            current_func["lines"].append(line)

    if current_func:
        functions.append(current_func)

    return {"state": {"functions": functions}}


CONTROL_FLOW_KEYWORDS = ["if ", "for ", "while ", "elif ", "else:", "try:", "except ", "with "]


@register_tool("check_complexity_tool")
def check_complexity_tool(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """Assign a simple 'complexity' score to each function."""

    functions = state.get("functions", [])
    for func in functions:
        lines = func.get("lines", [])
        complexity = 1
        for line in lines:
            for kw in CONTROL_FLOW_KEYWORDS:
                if kw in line:
                    complexity += 1
        func["complexity"] = complexity

    state["functions"] = functions
    return {"state": {"functions": functions}}


@register_tool("detect_issues_tool")
def detect_issues_tool(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """Simple static checks for complexity, long lines, and missing docstrings."""

    code: str = state.get("code", "")
    functions = state.get("functions", [])

    issues: List[str] = []

    for i, line in enumerate(code.splitlines(), start=1):
        if len(line) > 80:
            issues.append(f"Line {i} is longer than 80 characters.")

    for func in functions:
        name = func.get("name", "<unknown>")
        complexity = func.get("complexity", 1)
        if complexity > 5:
            issues.append(f"Function '{name}' looks complex (score={complexity}).")
        lines = func.get("lines", [])
        if len(lines) >= 2:
            first_body_line = lines[1].strip()
            if not (first_body_line.startswith('"""') or first_body_line.startswith("'''")):
                issues.append(f"Function '{name}' has no docstring.")

    return {"state": {"issues": issues, "issues_count": len(issues)}}


@register_tool("suggest_improvements_tool")
def suggest_improvements_tool(state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """Suggest improvements and compute a quality score, with loop control."""

    issues: List[str] = state.get("issues", [])
    issues_count: int = state.get("issues_count", len(issues))
    threshold: float = float(state.get("quality_threshold", 0.8))

    quality_score = 1.0 / (1.0 + max(issues_count, 0))

    suggestions: List[str] = []

    if issues_count == 0:
        suggestions.append("Code looks clean. Great job!")
    else:
        suggestions.append("Consider addressing the following issues:")
        suggestions.extend(issues)
        suggestions.append("Try reducing complexity and adding docstrings.")

    state_update: Dict[str, Any] = {
        "quality_score": quality_score,
        "suggestions": suggestions,
    }

    if quality_score >= threshold:
        next_node = None
    else:
        next_node = "check_complexity"

    return {
        "state": state_update,
        "next_node": next_node,
    }


def register_code_review_graph() -> str:
    """Build and register the code review graph."""

    graph_id = "code_review_mini_agent"

    nodes = {
        "extract_functions": Node(name="extract_functions", tool_name="extract_functions_tool"),
        "check_complexity": Node(name="check_complexity", tool_name="check_complexity_tool"),
        "detect_issues": Node(name="detect_issues", tool_name="detect_issues_tool"),
        "suggest_improvements": Node(name="suggest_improvements", tool_name="suggest_improvements_tool"),
    }

    edges = {
        "extract_functions": "check_complexity",
        "check_complexity": "detect_issues",
        "detect_issues": "suggest_improvements",
        "suggest_improvements": None,
    }

    graph = Graph(
        graph_id=graph_id,
        nodes=nodes,
        edges=edges,
        start_node="extract_functions",
        description="Code Review Mini-Agent: extract -> complexity -> issues -> suggestions (loop until good)."
    )

    graph_store.add(graph)
    return graph_id
