from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class WorkflowState(BaseModel):
    data: Dict[str, Any] = Field(default_factory=dict)

class Node(BaseModel):
    id: str
    action: str

class Edge(BaseModel):
    source: str
    target: str
    condition: Optional[str] = None

class GraphDefinition(BaseModel):
    nodes: List[Node]
    edges: List[Edge]
    entry_point: str

class ExecutionLog(BaseModel):
    step_id: str
    node_id: str
    input_state: Dict[str, Any]
    output_state: Dict[str, Any]
    status: str = "success"
    error: Optional[str] = None
