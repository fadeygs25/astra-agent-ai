"""Task planner - Analyzes tasks and creates execution plans"""

from typing import Dict, Any, List, Optional
import logging
import json

from ..models.schemas import TaskPlan
from ..config.settings import settings

logger = logging.getLogger(__name__)


class TaskPlanner:
    """Task planner using LLM with function calling support"""
    
    def __init__(self, llm_client=None, available_tools: Optional[List[Dict[str, Any]]] = None):
        self.llm_client = llm_client
        self.available_tools = available_tools or []
        self._init_llm_client()
    
    def _init_llm_client(self):
        """Initialize LLM client"""
        if self.llm_client:
            return
        
        if settings.LLM_PROVIDER == "openai":
            from openai import OpenAI
            if settings.OPENAI_API_KEY:
                self.llm_client = OpenAI(api_key=settings.OPENAI_API_KEY)
            else:
                logger.warning("OpenAI API key not configured")
        elif settings.LLM_PROVIDER == "anthropic":
            from anthropic import Anthropic
            if settings.ANTHROPIC_API_KEY:
                self.llm_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            else:
                logger.warning("Anthropic API key not configured")
    
    def set_available_tools(self, tools: List[Dict[str, Any]]):
        """Set available tools for planning"""
        self.available_tools = tools
    
    def plan_task(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        rag_context: Optional[str] = None
    ) -> TaskPlan:
        """Create execution plan for a task"""
        try:
            # Build prompt with RAG context if available
            prompt = self._build_planning_prompt(input_data, context, rag_context)
            
            # Call LLM with function calling if tools available
            if self.available_tools and settings.LLM_PROVIDER == "openai":
                plan_dict = self._call_llm_with_functions(prompt)
            else:
                plan_json = self._call_llm(prompt)
                plan_dict = json.loads(plan_json) if isinstance(plan_json, str) else plan_json
            
            # Create TaskPlan
            return TaskPlan(**plan_dict)
        
        except Exception as e:
            logger.error(f"Error planning task: {e}")
            # Return default plan
            return self._default_plan(input_data)
    
    def _build_planning_prompt(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]],
        rag_context: Optional[str] = None
    ) -> str:
        """Build planning prompt"""
        prompt = f"""
Analyze this task and create an execution plan.

Task Input:
{json.dumps(input_data, indent=2)}

Context:
{json.dumps(context or {}, indent=2)}
"""
        
        # Add RAG context if available
        if rag_context:
            prompt += f"""
Relevant Knowledge:
{rag_context}
"""
        
        # Add available tools information
        if self.available_tools:
            prompt += f"""
Available Tools:
{json.dumps([{"name": t.get("name"), "description": t.get("description")} for t in self.available_tools], indent=2)}
"""
        
        prompt += """
Create a step-by-step execution plan with:
1. Sub-tasks (list of steps to execute)
2. Tools needed for each sub-task (must use available tools)
3. Order of execution
4. Dependencies between sub-tasks

Return the plan as JSON with this structure:
{
    "task_id": "unique_task_id",
    "sub_tasks": [
        {
            "step": 1,
            "description": "step description",
            "tool": "tool_name",
            "inputs": {"key": "value"},
            "depends_on": []
        }
    ],
    "dependencies": [],
    "estimated_time": 0.0
}
"""
        return prompt
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM for planning"""
        if not self.llm_client:
            raise ValueError("LLM client not initialized")
        
        if settings.LLM_PROVIDER == "openai":
            response = self.llm_client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a task planning assistant. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        
        elif settings.LLM_PROVIDER == "anthropic":
            response = self.llm_client.messages.create(
                model=settings.LLM_MODEL,
                max_tokens=2000,
                system="You are a task planning assistant. Return only valid JSON.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text
        
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")
    
    def _call_llm_with_functions(self, prompt: str) -> Dict[str, Any]:
        """Call LLM with function calling for better tool selection"""
        if not self.llm_client or settings.LLM_PROVIDER != "openai":
            # Fallback to regular call
            plan_json = self._call_llm(prompt)
            return json.loads(plan_json) if isinstance(plan_json, str) else plan_json
        
        # Prepare function schemas
        functions = [
            {
                "name": "create_task_plan",
                "description": "Create a task execution plan",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_id": {"type": "string", "description": "Unique task identifier"},
                        "sub_tasks": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "step": {"type": "integer"},
                                    "description": {"type": "string"},
                                    "tool": {"type": "string"},
                                    "inputs": {"type": "object"},
                                    "depends_on": {"type": "array", "items": {"type": "integer"}}
                                },
                                "required": ["step", "description", "tool", "inputs"]
                            }
                        },
                        "estimated_time": {"type": "number"}
                    },
                    "required": ["task_id", "sub_tasks"]
                }
            }
        ]
        
        try:
            response = self.llm_client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a task planning assistant."},
                    {"role": "user", "content": prompt}
                ],
                functions=functions,
                function_call={"name": "create_task_plan"},
                temperature=0.3
            )
            
            # Extract function call result
            message = response.choices[0].message
            if message.function_call and message.function_call.name == "create_task_plan":
                return json.loads(message.function_call.arguments)
            else:
                # Fallback
                return json.loads(message.content) if message.content else {}
        
        except Exception as e:
            logger.error(f"Error in function calling: {e}")
            # Fallback to regular call
            plan_json = self._call_llm(prompt)
            return json.loads(plan_json) if isinstance(plan_json, str) else {}
    
    def _default_plan(self, input_data: Dict[str, Any]) -> TaskPlan:
        """Create default plan if planning fails"""
        return TaskPlan(
            task_id=f"task_{hash(str(input_data))}",
            sub_tasks=[
                {
                    "step": 1,
                    "description": "Process input data",
                    "tool": "process_data",
                    "inputs": input_data,
                    "depends_on": []
                }
            ],
            dependencies=[],
            estimated_time=1.0
        )
