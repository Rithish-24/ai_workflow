from __future__ import annotations

from typing import Any, Dict, Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.engine.models import Graph, GraphRun, Node
from app.engine.runner import execute_graph
from app.engine.storage import graph_store, run_store

router = APIRouter(prefix="/graph", tags=["graph"])


class CreateGraphRequest(BaseModel):
    """Minimal JSON schema to create a graph via API."""

    nodes: Dict[str, str]  # node_name -> tool_name
    edges: Dict[str, Optional[str]]
    start_node: str
    description: Optional[str] = None


class CreateGraphResponse(BaseModel):
    graph_id: str


class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any] = Field(default_factory=dict)


class RunGraphResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    log: Any


@router.post("/create", response_model=CreateGraphResponse)
async def create_graph(payload: CreateGraphRequest) -> CreateGraphResponse:
    graph_id = str(uuid4())

    nodes: Dict[str, Node] = {
        name: Node(name=name, tool_name=tool_name) for name, tool_name in payload.nodes.items()
    }

    if payload.start_node not in nodes:
        raise HTTPException(status_code=400, detail="start_node must be one of the defined nodes")

    graph = Graph(
        graph_id=graph_id,
        nodes=nodes,
        edges=payload.edges,
        start_node=payload.start_node,
        description=payload.description,
    )
    graph_store.add(graph)
    return CreateGraphResponse(graph_id=graph_id)


@router.post("/run", response_model=RunGraphResponse)
async def run_graph(payload: RunGraphRequest) -> RunGraphResponse:
    try:
        graph = graph_store.get(payload.graph_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Graph not found")

    run_id = str(uuid4())
    run = GraphRun(
        run_id=run_id,
        graph_id=graph.graph_id,
        state=dict(payload.initial_state),
    )
    run_store.add(run)

    run = await execute_graph(graph, run)

    return RunGraphResponse(
        run_id=run.run_id,
        final_state=run.state,
        log=run.log,
    )


@router.get("/state/{run_id}", response_model=GraphRun)
async def get_run_state(run_id: str) -> GraphRun:
    try:
        run = run_store.get(run_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Run not found")
    return run
