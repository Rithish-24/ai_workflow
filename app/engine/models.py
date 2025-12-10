from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional, Literal

from pydantic import BaseModel, Field


class Node(BaseModel):
    """A single node in the graph.

    - name: logical name of the node
    - tool_name: which registered tool (function) to call
    - config: extra configuration passed into the tool
    """

    name: str
    tool_name: str
    config: Dict[str, Any] = Field(default_factory=dict)


class Graph(BaseModel):
    """Graph definition.

    - graph_id: unique ID
    - nodes: mapping node_name -> Node
    - edges: default next node for each node (may be overridden by tool logic)
    - start_node: entry node
    - description: optional human description
    """

    graph_id: str
    nodes: Dict[str, Node]
    edges: Dict[str, Optional[str]]
    start_node: str
    description: Optional[str] = None


class ExecutionLogEntry(BaseModel):
    node_name: str
    started_at: datetime
    finished_at: datetime
    status: Literal["success", "error"]
    error: Optional[str] = None
    state_snapshot: Dict[str, Any] = Field(default_factory=dict)


class GraphRun(BaseModel):
    run_id: str
    graph_id: str
    status: Literal["pending", "running", "completed", "failed"] = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    current_node: Optional[str] = None
    state: Dict[str, Any] = Field(default_factory=dict)
    log: List[ExecutionLogEntry] = Field(default_factory=list)
