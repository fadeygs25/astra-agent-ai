from typing import Dict, Any, Optional
import logging
import time
from datetime import datetime

from app.schemas import StandardizedInput, OutputSchema, CaseStatus
from .task_planner import TaskPlanner
from .tool_calling import ToolCalling
from .validator import Validator
from app.services.rag.rag_system import RAGSystem
from app.services.guardrails.guardrails_pipeline import GuardrailsPipeline

logger = logging.getLogger(__name__)

class Agent:

    def __init__(
        self,
        task_planner: Optional[TaskPlanner] = None,
        tool_calling: Optional[ToolCalling] = None,
        validator: Optional[Validator] = None,
        rag_system: Optional[RAGSystem] = None,
        guardrails: Optional[GuardrailsPipeline] = None
    ):
        self.task_planner = task_planner or TaskPlanner()
        self.tool_calling = tool_calling or ToolCalling()
        self.validator = validator or Validator()
        self.rag_system = rag_system
        self.guardrails = guardrails or GuardrailsPipeline()

        if self.tool_calling:
            tools = self.tool_calling.get_tool_schemas()
            self.task_planner.set_available_tools(tools)

    def process(
        self,
        input_data: StandardizedInput,
        context: Optional[Dict[str, Any]] = None,
        use_rag: bool = True
    ) -> OutputSchema:

        start_time = time.time()

        try:
            logger.info(f"Processing case: {input_data.case_id}")

            input_guardrails_result = self.guardrails.process_input(input_data.dict())
            if input_guardrails_result.get("pii_detected"):
                logger.info(f"PII detected in input: {len(input_guardrails_result.get('pii_entities', []))} entities")

            rag_context = None
            if use_rag and self.rag_system:
                try:

                    question = self._generate_rag_question(input_data)
                    rag_result = self.rag_system.query(question, top_k=3)
                    rag_context = f"Knowledge: {rag_result.answer}\nSources: {', '.join(rag_result.sources)}"
                    logger.debug(f"RAG context retrieved: {len(rag_context)} chars")
                except Exception as e:
                    logger.warning(f"RAG query failed: {e}, continuing without RAG")

            plan = self.task_planner.plan_task(
                input_data.input_data,
                context,
                rag_context
            )
            logger.debug(f"Task plan created: {plan.task_id}")

            execution_results = self._execute_plan(plan, input_data)

            output_data = self._build_output(
                input_data,
                execution_results,
                plan
            )

            validation_result = self.validator.validate_all(output_data.dict())

            confidence = self._calculate_confidence(execution_results, validation_result)

            preliminary_status = self._determine_status(validation_result, confidence)
            guardrails_output_data = {
                "case_id": input_data.case_id,
                "status": preliminary_status.value if hasattr(preliminary_status, 'value') else str(preliminary_status),
                "confidence": confidence,
                "data": output_data.dict(),
                **output_data.dict()
            }

            output_guardrails_result = self.guardrails.process_output(guardrails_output_data)
            
            validation_result["guardrails"] = output_guardrails_result
            
            if output_guardrails_result.get("requires_escalation"):
                logger.warning(f"Case {input_data.case_id} requires escalation based on rules")
            if output_guardrails_result.get("requires_approval"):
                logger.warning(f"Case {input_data.case_id} requires manual approval")

            status = self._determine_status(validation_result, confidence, output_guardrails_result)

            processing_time = time.time() - start_time

            output_data["guardrails"] = {
                "input": input_guardrails_result,
                "output": output_guardrails_result
            }

            output = OutputSchema(
                case_id=input_data.case_id,
                status=status,
                confidence=confidence,
                data=output_data.dict(),
                timestamp=datetime.now(),
                processing_time=processing_time
            )

            logger.info(f"Case {input_data.case_id} processed: {status} (confidence: {confidence:.2f})")

            return output

        except Exception as e:
            logger.error(f"Error processing case {input_data.case_id}: {e}")

            return OutputSchema(
                case_id=input_data.case_id,
                status=CaseStatus.EXCEPTION,
                confidence=0.0,
                data={"error": str(e)},
                timestamp=datetime.now(),
                processing_time=time.time() - start_time
            )

    def _generate_rag_question(self, input_data: StandardizedInput) -> str:

        subject = input_data.input_data.get("subject", "")
        body = input_data.input_data.get("body", "")

        if subject:
            return f"What are the rules and processes for: {subject}"
        elif body:

            return f"What are the rules and processes related to this request?"
        else:
            return "What are the general business rules and processes?"

    def _execute_plan(
        self,
        plan,
        input_data: StandardizedInput
    ) -> Dict[str, Any]:

        results = {}

        for sub_task in plan.sub_tasks:
            step = sub_task.get("step", 0)
            tool_name = sub_task.get("tool")
            inputs = sub_task.get("inputs", {})

            inputs["case_id"] = input_data.case_id
            inputs["input_data"] = input_data.input_data

            logger.debug(f"Executing step {step}: {tool_name}")

            tool_result = self.tool_calling.execute_tool(tool_name, inputs)
            results[f"step_{step}"] = tool_result

        return results

    def _build_output(
        self,
        input_data: StandardizedInput,
        execution_results: Dict[str, Any],
        plan
    ) -> Dict[str, Any]:

        output_data = {
            "input": input_data.input_data,
            "execution_results": execution_results,
            "plan": plan.dict() if hasattr(plan, 'dict') else plan
        }

        if execution_results:
            last_step = max(execution_results.keys(), key=lambda x: int(x.split('_')[1]) if '_' in x else 0)
            last_result = execution_results[last_step]
            if last_result.get("success") and "result" in last_result:
                output_data["result"] = last_result["result"]

        return output_data

    def _calculate_confidence(
        self,
        execution_results: Dict[str, Any],
        validation_result: Dict[str, Any]
    ) -> float:

        confidence = 1.0

        if not validation_result.get("schema_valid"):
            confidence -= 0.3

        if not validation_result.get("business_rules_valid"):
            confidence -= 0.2

        if not validation_result.get("data_quality_valid"):
            confidence -= 0.1

        failed_steps = sum(
            1 for r in execution_results.values()
            if not r.get("success", True)
        )
        if failed_steps > 0:
            confidence -= 0.1 * failed_steps

        return max(0.0, min(1.0, confidence))

    def _determine_status(
        self,
        validation_result: Dict[str, Any],
        confidence: float,
        guardrails_result: Optional[Dict[str, Any]] = None
    ) -> CaseStatus:

        if guardrails_result:
            if guardrails_result.get("requires_escalation"):
                return CaseStatus.EXCEPTION
            if guardrails_result.get("requires_approval"):
                return CaseStatus.EXCEPTION
            if not guardrails_result.get("schema_valid", True):
                return CaseStatus.EXCEPTION

        if not validation_result.get("overall_valid"):
            return CaseStatus.EXCEPTION

        if confidence < 0.8:
            return CaseStatus.EXCEPTION

        return CaseStatus.COMPLETED