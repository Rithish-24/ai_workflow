from typing import Dict

from .models import Graph, GraphRun


class GraphStore:
    """In-memory storage for graphs."""

    def __init__(self) -> None:
        self._graphs: Dict[str, Graph] = {}

    def add(self, graph: Graph) -> None:
        self._graphs[graph.graph_id] = graph

    def get(self, graph_id: str) -> Graph:
        if graph_id not in self._graphs:
            raise KeyError(f"Graph '{graph_id}' not found")
        return self._graphs[graph_id]

    def all(self) -> Dict[str, Graph]:
        return dict(self._graphs)


class RunStore:
    """In-memory storage for graph runs."""

    def __init__(self) -> None:
        self._runs: Dict[str, GraphRun] = {}

    def add(self, run: GraphRun) -> None:
        self._runs[run.run_id] = run

    def get(self, run_id: str) -> GraphRun:
        if run_id not in self._runs:
            raise KeyError(f"Run '{run_id}' not found")
        return self._runs[run_id]

    def update(self, run: GraphRun) -> None:
        self._runs[run.run_id] = run

    def all(self) -> Dict[str, GraphRun]:
        return dict(self._runs)


graph_store = GraphStore()
run_store = RunStore()
