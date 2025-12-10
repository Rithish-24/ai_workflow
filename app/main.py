from __future__ import annotations

from fastapi import FastAPI

from app.api.graph import router as graph_router
from app.examples.code_review import register_code_review_graph


def create_app() -> FastAPI:
    app = FastAPI(
        title="Agent Workflow Engine",
        description=(
            "Minimal workflow/graph engine with nodes, state, edges, branching & looping.\n"
            "Includes a Code Review Mini-Agent example."
        ),
        version="0.1.0",
    )

    app.include_router(graph_router)

    @app.on_event("startup")
    async def startup_event() -> None:
        register_code_review_graph()

    return app


app = create_app()
