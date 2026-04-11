from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class Node(BaseModel):
    id: str
    type: str
    x: float
    y: float
    attributes: Dict[str, Any] = {}

class EdgeSourceDestination(BaseModel):
    id: str

class Edge(BaseModel):
    src: EdgeSourceDestination
    dst: EdgeSourceDestination

class WorldGraph(BaseModel):
    Nodes: List[Node]
    Edges: List[Edge]
