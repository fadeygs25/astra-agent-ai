import json
import logging
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.schemas import TaskPlan

logger = logging.getLogger(__name__)


class TaskPlanner:

    def __init__(self, llm_client=None, available_tools: Optional[List[Dict[str, Any]]] = None):
        self.llm_client = llm_client
        self.available_tools = available_tools or []
        self._init_llm_client()

    def _init_llm_client(self):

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

        self.available_tools = tools

    def plan_task(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        rag_context: Optional[str] = None,
    ) -> TaskPlan:

        try:

            prompt = self._build_planning_prompt(input_data, context, rag_context)

            if self.available_tools and settings.LLM_PROVIDER == "openai":
                plan_dict = self._call_llm_with_functions(prompt)
            else:
                plan_json = self._call_llm(prompt)
                plan_dict = json.loads(plan_json) if isinstance(plan_json, str) else plan_json

            return TaskPlan(**plan_dict)

        except Exception as e:
            logger.error(f"Error planning task: {e}")

            return self._default_plan(input_data)

    def _build_planning_prompt(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]],
        rag_context: Optional[str] = None,
    ) -> str:

        prompt = f"""
Analyze this task and create an execution plan.

Task Input:
{json.dumps(input_data, indent=2)}

Context:
{json.dumps(context or {}, indent=2)}

Relevant Knowledge:
{rag_context}

Available Tools:
{json.dumps([{"name": t.get("name"), "description": t.get("description")} for t in self.available_tools], indent=2)}

Create a step-by-step execution plan with:
1. Sub-tasks (list of steps to execute)
2. Tools needed for each sub-task (must use available tools)
3. Order of execution
4. Dependencies between sub-tasks

Return the plan as JSON with this structure:
{{
    "task_id": "unique_task_id",
    "sub_tasks": [
        {{
            "step": 1,
            "description": "step description",
            "tool": "tool_name",
            "inputs": {{"key": "value"}},
            "depends_on": []
        }}
    ],
    "dependencies": [],
    "estimated_time": 0.0
}}
"""
        return prompt

    def _call_llm(self, prompt: str) -> str:
        """Call LLM to generate response"""
        if not self.llm_client:
            raise ValueError("LLM client not initialized")

        if settings.LLM_PROVIDER == "openai":
            response = self.llm_client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a task planning assistant. Return only valid JSON.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                response_format={"type": "json_object"},
            )
            return response.choices[0].message.content or "{}"

        elif settings.LLM_PROVIDER == "anthropic":
            response = self.llm_client.messages.create(
                model=settings.LLM_MODEL,
                max_tokens=2000,
                system="You are a task planning assistant. Return only valid JSON.",
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text
            return str(text) if text is not None else "{}"

        else:
            raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")

    def _call_llm_with_functions(self, prompt: str) -> Dict[str, Any]:

        if not self.llm_client or settings.LLM_PROVIDER != "openai":
            plan_json = self._call_llm(prompt)
            if isinstance(plan_json, str):
                parsed = json.loads(plan_json)
                return parsed if isinstance(parsed, dict) else {}
            return plan_json if isinstance(plan_json, dict) else {}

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
                                    "depends_on": {"type": "array", "items": {"type": "integer"}},
                                },
                                "required": ["step", "description", "tool", "inputs"],
                            },
                        },
                        "estimated_time": {"type": "number"},
                    },
                    "required": ["task_id", "sub_tasks"],
                },
            }
        ]

        try:
            response = self.llm_client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a task planning assistant."},
                    {"role": "user", "content": prompt},
                ],
                functions=functions,
                function_call={"name": "create_task_plan"},
                temperature=0.3,
            )

            message = response.choices[0].message
            if message.function_call and message.function_call.name == "create_task_plan":
                args = message.function_call.arguments
                if isinstance(args, str):
                    parsed = json.loads(args)
                    return parsed if isinstance(parsed, dict) else {}
                return args if isinstance(args, dict) else {}
            else:
                content = message.content
                if content:
                    parsed = json.loads(content) if isinstance(content, str) else content
                    return parsed if isinstance(parsed, dict) else {}
                return {}

        except Exception as e:
            logger.error(f"Error in function calling: {e}")
            plan_json = self._call_llm(prompt)
            if isinstance(plan_json, str):
                parsed = json.loads(plan_json)
                return parsed if isinstance(parsed, dict) else {}
            return plan_json if isinstance(plan_json, dict) else {}

    def _default_plan(self, input_data: Dict[str, Any]) -> TaskPlan:

        return TaskPlan(
            task_id=f"task_{hash(str(input_data))}",
            sub_tasks=[
                {
                    "step": 1,
                    "description": "Process input data",
                    "tool": "process_data",
                    "inputs": input_data,
                    "depends_on": [],
                }
            ],
            dependencies=[],
            estimated_time=1.0,
        )
