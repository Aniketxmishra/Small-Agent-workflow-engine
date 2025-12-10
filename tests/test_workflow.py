import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.engine.core import GraphEngine
from app.tools.registry import get_registry
from app.workflows.code_review import create_code_review_workflow

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "Workflow Engine is running" in response.json()["message"]

def test_sample_workflow_execution():
    initial_state = {
        "code": "def hello():\n    print('hello')\n    return True\n\ndef complex_logic():\n    # " + "very long line " * 5 + "\n    pass"
    }
    
    response = client.post("/graph/run", json={
        "graph_id": "sample-code-review",
        "initial_state": initial_state
    })
    
    assert response.status_code == 200
    data = response.json()
    
    final_state = data["final_state"]
    assert "functions" in final_state
    assert "hello" in final_state["functions"]
    assert "complex_logic" in final_state["functions"]
    
    assert "issues" in final_state
    assert any("print" in issue for issue in final_state["issues"])
    
    assert final_state["quality_score"] >= 80
    
    logs = data["logs"]
    improve_steps = [log for log in logs if log["node_id"] == "node_improve"]
    assert len(improve_steps) >= 4

def test_create_and_run_custom_graph():
    graph_def = {
        "nodes": [
            {"id": "step1", "action": "extract_functions"}
        ],
        "edges": [],
        "entry_point": "step1"
    }
    
    create_response = client.post("/graph/create", json={"graph_def": graph_def})
    assert create_response.status_code == 200
    graph_id = create_response.json()["graph_id"]
    
    run_response = client.post("/graph/run", json={
        "graph_id": graph_id,
        "initial_state": {"code": "def foo(): pass"}
    })
    assert run_response.status_code == 200
    data = run_response.json()
    assert "functions" in data["final_state"]
    assert "foo" in data["final_state"]["functions"]
