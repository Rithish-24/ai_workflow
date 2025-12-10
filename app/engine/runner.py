from __future__ import annotations

import inspect
from datetime import datetime
from typing import Any, Dict, Optional

from .models import Graph, GraphRun, ExecutionLogEntry
from .registry import tool_registry
from .storage import run_store


async def _call_tool(tool_name: str, state: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
    """Call a tool (sync or async) and normalize the result into a dict."""

    func = tool_registry.get(tool_name)

    if inspect.iscoroutinefunction(func):
        result = await func(state, config)
    else:
        result = func(state, config)

    if result is None:
        return {}
    if not isinstance(result, dict):
        raise ValueError(f"Tool '{tool_name}' must return dict or None, got {type(result)}")
    return result


async def execute_graph(graph: Graph, run: GraphRun) -> GraphRun:
    """Execute a graph synchronously (step-by-step) until completion.

    Branching & looping are supported by allowing tools to return "next_node"
    to override the default edge.
    """

    run.status = "running"
    run.current_node = graph.start_node
    run_store.update(run)

    state = run.state

    while run.current_node is not None:
        node_name = run.current_node
        node = graph.nodes[node_name]

        started_at = datetime.utcnow()
        error_message: Optional[str] = None
        status: str = "success"

        try:
            result = await _call_tool(node.tool_name, state, node.config)

            # Merge state if "state" returned
            if "state" in result:
                new_state = result["state"]
                if not isinstance(new_state, dict):
                    raise ValueError("Returned 'state' must be a dict")
                state.update(new_state)

            # Override next node if provided
            next_node = result.get("next_node")
            if next_node is not None:
                if next_node not in graph.nodes and next_node is not None:
                    raise KeyError(f"Next node '{next_node}' not found in graph")
                run.current_node = next_node
            else:
                # Use default edge mapping
                run.current_node = graph.edges.get(node_name)

        except Exception as exc:  # noqa: BLE001
            status = "error"
            error_message = str(exc)
            run.status = "failed"
            run.current_node = None
        finally:
            finished_at = datetime.utcnow()
            run.state = state
            run.updated_at = finished_at

            run.log.append(
                ExecutionLogEntry(
                    node_name=node_name,
                    started_at=started_at,
                    finished_at=finished_at,
                    status=status,  # type: ignore[arg-type]
                    error=error_message,
                    state_snapshot=dict(state),
                )
            )
            run_store.update(run)

        if run.status == "failed":
            break

    if run.status != "failed":
        run.status = "completed"
        run.updated_at = datetime.utcnow()
        run_store.update(run)

    return run
