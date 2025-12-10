import asyncio
from typing import Dict, Any, List, Callable, Optional
from .models import GraphDefinition, WorkflowState, ExecutionLog, Node, Edge
import logging

logger = logging.getLogger(__name__)

class GraphEngine:
    def __init__(self, graph_def: GraphDefinition, tool_registry: Dict[str, Callable]):
        self.graph_def = graph_def
        self.tool_registry = tool_registry
        self.nodes_map = {node.id: node for node in graph_def.nodes}
        self.edges_map = self._build_edges_map()
        self.logs: List[ExecutionLog] = []

    def _build_edges_map(self) -> Dict[str, List[Edge]]:
        mapping = {}
        for edge in self.graph_def.edges:
            if edge.source not in mapping:
                mapping[edge.source] = []
            mapping[edge.source].append(edge)
        return mapping

    async def run(self, initial_state: Dict[str, Any]) -> Dict[str, Any]:
        current_state = WorkflowState(data=initial_state)
        current_node_id = self.graph_def.entry_point
        
        max_steps = 50
        steps = 0

        while current_node_id and steps < max_steps:
            steps += 1
            node = self.nodes_map.get(current_node_id)
            if not node:
                raise ValueError(f"Node {current_node_id} not found in graph.")

            action_func = self.tool_registry.get(node.action)
            if not action_func:
                raise ValueError(f"Tool {node.action} not found in registry.")

            logger.info(f"Executing node: {current_node_id} with action: {node.action}")
            
            input_data = current_state.data.copy()
            
            try:
                if asyncio.iscoroutinefunction(action_func):
                    result = await action_func(current_state.data)
                else:
                    result = action_func(current_state.data)
                
                if isinstance(result, dict):
                    current_state.data.update(result)
                
                self.logs.append(ExecutionLog(
                    step_id=str(steps),
                    node_id=current_node_id,
                    input_state=input_data,
                    output_state=current_state.data.copy(),
                    status="success"
                ))

            except Exception as e:
                logger.error(f"Error executing node {current_node_id}: {e}")
                self.logs.append(ExecutionLog(
                    step_id=str(steps),
                    node_id=current_node_id,
                    input_state=input_data,
                    output_state=current_state.data.copy(),
                    status="error",
                    error=str(e)
                ))
                raise e

            next_node_id = self._get_next_node(current_node_id, current_state.data)
            
            if next_node_id is None:
                logger.info("Workflow finished (no outgoing edges or terminal state).")
                break
            
            current_node_id = next_node_id

        return {
            "final_state": current_state.data,
            "logs": [log.model_dump() for log in self.logs]
        }

    def _get_next_node(self, current_node_id: str, state: Dict[str, Any]) -> Optional[str]:
        edges = self.edges_map.get(current_node_id, [])
        
        if not edges:
            return None
        
        for edge in edges:
            if edge.condition:
                condition_func = self.tool_registry.get(edge.condition)
                if condition_func:
                    if condition_func(state):
                        return edge.target
                else:
                    logger.warning(f"Condition tool {edge.condition} not found.")
            else:
                return edge.target
        
        return None
