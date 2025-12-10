# Simple Workflow Engine

A lightweight, Python-based workflow engine that allows defining and executing graph-based workflows with nodes, edges, branching, and looping.

**🚀 [Live Demo](https://agentworkflowengine.streamlit.app/)**

## Features

- **Graph-based Execution**: Define workflows as nodes and edges.
- **Shared State**: State flows between nodes and is modified by them.
- **Branching & Looping**: Support for conditional edges and cycles.
- **Tool Registry**: Simple registry for python functions (tools).
- **FastAPI Interface**: Create and run workflows via HTTP APIs.

## Project Structure

- `app/engine/`: Core graph engine and models.
- `app/tools/`: Tool registry and definitions.
- `app/workflows/`: Sample workflow definitions.
- `app/api/`: API endpoints (in `main.py`).
- `tests/`: Unit tests.

## How to Run

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Server**:
    ```bash
    uvicorn app.main:app --reload
    ```

3.  **Run Tests**:
    ```bash
    pytest tests/test_workflow.py -v
    ```

4.  **Run Frontend (Optional)**:
    ```bash
    streamlit run streamlit_app.py
    ```

## API Usage

### Create a Graph
`POST /graph/create`
```json
{
  "graph_def": {
    "nodes": [{"id": "step1", "action": "my_tool"}],
    "edges": [],
    "entry_point": "step1"
  }
}
```

### Run a Graph
`POST /graph/run`
```json
{
  "graph_id": "sample-code-review",
  "initial_state": {"code": "def foo(): pass"}
}
```

### Get Run State
`GET /graph/state/{run_id}`

## Sample Workflow: Code Review Agent

The project includes a pre-registered workflow `sample-code-review` that:
1.  Extracts functions from code.
2.  Checks complexity.
3.  Detects issues.
4.  Suggests improvements.
5.  Loops until quality score meets the threshold.

## Future Improvements

- **Persistence**: Use a database (SQLite/Postgres) instead of in-memory storage.
- **Async Tools**: Fully leverage async/await for long-running tools.
- **Streaming**: Add WebSocket support for real-time logs.
- **Visualizer**: A frontend to visualize the graph execution.

<p align="center">
  <em>Made by Aniket.</em><br>
  <img src="https://raw.githubusercontent.com/mayhemantt/mayhemantt/Update/svg/Bottom.svg" height="100">
</p>
