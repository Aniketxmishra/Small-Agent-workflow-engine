import uuid
from typing import Dict, Any
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel

from app.engine.models import GraphDefinition, WorkflowState
from app.engine.core import GraphEngine
from app.tools.registry import get_registry
from app.workflows.code_review import code_review_graph_def

graphs: Dict[str, GraphDefinition] = {}
runs: Dict[str, Dict[str, Any]] = {}

sample_id = "sample-code-review"
graphs[sample_id] = code_review_graph_def

app = FastAPI(title="Workflow Engine API")

class CreateGraphRequest(BaseModel):
    graph_def: GraphDefinition

class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]

@app.post("/graph/create")
async def create_graph(request: CreateGraphRequest):
    graph_id = str(uuid.uuid4())
    graphs[graph_id] = request.graph_def
    return {"graph_id": graph_id}

@app.post("/graph/run")
async def run_graph(request: RunGraphRequest):
    graph_id = request.graph_id
    if graph_id not in graphs:
        raise HTTPException(status_code=404, detail="Graph not found")
    
    graph_def = graphs[graph_id]
    engine = GraphEngine(graph_def, get_registry())
    
    try:
        result = await engine.run(request.initial_state)
        
        run_id = str(uuid.uuid4())
        runs[run_id] = {
            "status": "completed",
            "result": result
        }
        
        return {
            "run_id": run_id,
            "final_state": result["final_state"],
            "logs": result["logs"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph/state/{run_id}")
async def get_run_state(run_id: str):
    if run_id not in runs:
        raise HTTPException(status_code=404, detail="Run not found")
    return runs[run_id]

@app.get("/")
async def root():
    return {"message": "Workflow Engine is running. Use /docs for API documentation."}
