# Agent Workflow Engine 🔁

> Minimal Python backend for an AI Engineering assignment – a tiny workflow engine inspired by LangGraph.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Status](https://img.shields.io/badge/Status-Assignment%20Ready-success)

---

## ✨ Overview

This repository implements a **simple but meaningful backend** for an AI Engineering internship assignment:

- A minimal **workflow / graph engine**
- A **tool registry** (Python functions as tools)
- **FastAPI** API endpoints to create & run graphs
- An example workflow: **Code Review Mini-Agent (Option A)** from the assignment PDF

Everything is pure backend – no ML, no frontend. Designed to be **clean, readable, and easy to extend**.

---

## 📂 Project Structure

```text
app/
  ├─ engine/      # Core workflow engine
  ├─ api/         # FastAPI routes
  ├─ examples/    # Example workflows (Code Review Agent)
  └─ main.py      # FastAPI entrypoint
README.md
requirements.txt
```

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create & activate virtual env (optional but recommended)

```bash
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\\Scripts\\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

Server runs at: `http://127.0.0.1:8000`

- Swagger UI → `http://127.0.0.1:8000/docs`
- ReDoc     → `http://127.0.0.1:8000/redoc`

---

## 🌐 API Endpoints

All endpoints are under the `/graph` prefix.

### `POST /graph/create`

Create a new graph dynamically.

```json
{
  "nodes": {
    "extract_functions": "extract_functions_tool",
    "check_complexity": "check_complexity_tool"
  },
  "edges": {
    "extract_functions": "check_complexity",
    "check_complexity": null
  },
  "start_node": "extract_functions",
  "description": "My simple graph"
}
```

Returns:

```json
{ "graph_id": "<generated-uuid>" }
```

---

### `POST /graph/run`

Run an existing graph.

```json
{
  "graph_id": "code_review_mini_agent",
  "initial_state": {
    "code": "def foo(x):\n    if x > 0:\n        return x\n",
    "quality_threshold": 0.7
  }
}
```

Returns run id, final state, and execution log.

---

### `GET /graph/state/{run_id}`

Fetch the latest state and full log for a given run.

---

## 🧠 Engine Design

- **State**: a `dict` flowing between nodes (`GraphRun.state`)
- **Nodes**: Pydantic `Node` models → each calls a registered tool
- **Tools**: plain Python functions, registered via `@register_tool`
- **Graphs**: define nodes, edges, and `start_node`
- **Runs**: tracked with `GraphRun`, including logs & timestamps

### Branching & Looping

Tools can return:

```python
{
  "state": { ... },        # state updates
  "next_node": "node_name" # optional override of default edge
}
```

This is how:

- **branching** is implemented (choose different next nodes)
- **looping** is implemented (jump back to a previous node)

---

## 🧪 Example: Code Review Mini-Agent (Option A)

Implemented in `app/examples/code_review.py`.

Steps:

1. **Extract functions** (`extract_functions_tool`)
2. **Check complexity** (`check_complexity_tool`)
3. **Detect basic issues** (`detect_issues_tool`)
4. **Suggest improvements** (`suggest_improvements_tool`)
5. Loop until `quality_score >= quality_threshold`

`quality_score` is a simple heuristic: `1 / (1 + issues_count)`.

---

## ✅ Assignment Requirements Mapping

- Nodes as Python functions → `app/engine/registry.py`, `app/examples/code_review.py`
- Shared state dict → `GraphRun.state`
- Edges → `Graph.edges`
- Branching & looping → `next_node` in tool return
- Tool registry → `ToolRegistry` + `@register_tool`
- FastAPI endpoints → `app/api/graph.py`
- Example workflow (Option A) → `app/examples/code_review.py`

This matches the assignment PDF expectations.

---

## 🧭 What I’d Improve With More Time

- Persist graphs & runs in **SQLite/Postgres** instead of in-memory
- Add **WebSocket streaming** of node-by-node logs
- Run executions as **background tasks** for long-running workflows
- Add richer conditional routing (DSL or config for conditions)
- Add unit tests & type-checking (mypy)

---

## 📜 License

Add your preferred license here (e.g. MIT).

---

Happy to iterate and extend this further if needed. 🚀
