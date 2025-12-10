from app.tools.registry import tool, get_registry
from app.engine.models import GraphDefinition, Node, Edge

@tool("extract_functions")
def extract_functions(state: dict) -> dict:
    code = state.get("code", "")
    functions = []
    for line in code.split("\n"):
        line = line.strip()
        if line.startswith("def "):
            func_name = line[4:].split("(")[0].strip()
            functions.append(func_name)
    return {"functions": functions, "log": state.get("log", []) + ["Extracted functions"]}

@tool("check_complexity")
def check_complexity(state: dict) -> dict:
    functions = state.get("functions", [])
    complex_funcs = [f for f in functions if len(f) > 15]
    return {"complexity_score": len(complex_funcs), "log": state.get("log", []) + ["Checked complexity"]}

@tool("detect_issues")
def detect_issues(state: dict) -> dict:
    code = state.get("code", "")
    issues = []
    if "print(" in code:
        issues.append("Avoid using print statements in production.")
    return {"issues": issues, "log": state.get("log", []) + ["Detected issues"]}

@tool("suggest_improvements")
def suggest_improvements(state: dict) -> dict:
    issues = state.get("issues", [])
    suggestions = [f"Fix: {issue}" for issue in issues]
    current_score = state.get("quality_score", 0)
    new_score = current_score + 20
    return {"suggestions": suggestions, "quality_score": new_score, "log": state.get("log", []) + ["Suggested improvements"]}

@tool("check_quality_gate")
def check_quality_gate(state: dict) -> bool:
    score = state.get("quality_score", 0)
    return score >= 80

def create_code_review_workflow() -> GraphDefinition:
    nodes = [
        Node(id="node_extract", action="extract_functions"),
        Node(id="node_complexity", action="check_complexity"),
        Node(id="node_issues", action="detect_issues"),
        Node(id="node_improve", action="suggest_improvements"),
    ]

    edges = [
        Edge(source="node_extract", target="node_complexity"),
        Edge(source="node_complexity", target="node_issues"),
        Edge(source="node_issues", target="node_improve"),
    ]
    
    return GraphDefinition(
        nodes=nodes,
        edges=edges,
        entry_point="node_extract"
    )

@tool("needs_more_work")
def needs_more_work(state: dict) -> bool:
    return state.get("quality_score", 0) < 80

code_review_edges = [
    Edge(source="node_extract", target="node_complexity"),
    Edge(source="node_complexity", target="node_issues"),
    Edge(source="node_issues", target="node_improve"),
    Edge(source="node_improve", target="node_issues", condition="needs_more_work"),
]

code_review_graph_def = GraphDefinition(
    nodes=[
        Node(id="node_extract", action="extract_functions"),
        Node(id="node_complexity", action="check_complexity"),
        Node(id="node_issues", action="detect_issues"),
        Node(id="node_improve", action="suggest_improvements"),
    ],
    edges=code_review_edges,
    entry_point="node_extract"
)
