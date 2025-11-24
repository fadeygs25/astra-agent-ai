"""
Task-related Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class TaskPlan(BaseModel):
    """Task plan schema"""
    task_id: str = Field(..., description="Task identifier")
    sub_tasks: List[Dict[str, Any]] = Field(..., description="List of sub-tasks")
    dependencies: List[str] = Field(default_factory=list, description="Task dependencies")
    estimated_time: Optional[float] = Field(None, description="Estimated time in seconds")


