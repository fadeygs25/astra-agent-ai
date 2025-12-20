import logging
import time
from datetime import datetime
from typing import Any, Dict, Optional, Tuple

from app.schemas import CaseStatus, OutputSchema, StandardizedInput
from app.services.guardrails.guardrails_pipeline import GuardrailsPipeline
from app.services.rag.rag_system import RAGSystem

from .task_planner import TaskPlanner
from .tool_calling import ToolCalling
from .validator import Validator

logger = logging.getLogger(__name__)


class Agent:

    def __init__(
        self,
        task_planner: Optional[TaskPlanner] = None,
        tool_calling: Optional[ToolCalling] = None,
        validator: Optional[Validator] = None,
        rag_system: Optional[RAGSystem] = None,
        guardrails: Optional[GuardrailsPipeline] = None,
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
        use_rag: bool = True,
    ) -> OutputSchema:

        start_time = time.time()

        try:
            logger.info(f"Processing case: {input_data.case_id}")

            input_guardrails_result = self._process_input_guardrails(input_data)
            rag_context = self._get_rag_context(input_data, use_rag)
            plan = self.task_planner.plan_task(input_data.input_data, context, rag_context)
            logger.debug(f"Task plan created: {plan.task_id}")

            execution_results = self._execute_plan(plan, input_data)
            output_data = self._build_output(input_data, execution_results, plan)
            confidence = self._calculate_confidence_preliminary(execution_results)
            logger.debug(
                f"Preliminary confidence: {confidence}, execution_results keys: {list(execution_results.keys())}"
            )

            status, output_guardrails_result = self._process_with_guardrails(
                input_data, output_data, confidence
            )

            output_data["guardrails"] = {
                "input": input_guardrails_result,
                "output": output_guardrails_result,
            }

            confidence, status = self._validate_and_adjust(
                input_data, output_data, confidence, status
            )

            processing_time = time.time() - start_time
            return self._create_final_output(
                input_data, output_data, status, confidence, processing_time
            )

        except Exception as e:
            logger.error(f"Error processing case {input_data.case_id}: {e}")
            return self._create_error_output(input_data, str(e), time.time() - start_time)

    def _process_input_guardrails(self, input_data: StandardizedInput) -> Dict[str, Any]:
        """Process input through guardrails"""
        result = self.guardrails.process_input(input_data.dict())
        if result.get("pii_detected"):
            logger.info(f"PII detected in input: {len(result.get('pii_entities', []))} entities")
        return result

    def _get_rag_context(self, input_data: StandardizedInput, use_rag: bool) -> Optional[str]:
        """Get RAG context if enabled"""
        if not use_rag or not self.rag_system:
            return None

        try:
            question = self._generate_rag_question(input_data)
            rag_result = self.rag_system.query(question, top_k=3)
            rag_context = (
                f"Knowledge: {rag_result.answer}\nSources: {', '.join(rag_result.sources)}"
            )
            logger.debug(f"RAG context retrieved: {len(rag_context)} chars")
            return rag_context
        except Exception as e:
            logger.warning(f"RAG query failed: {e}, continuing without RAG")
            return None

    def _process_with_guardrails(
        self,
        input_data: StandardizedInput,
        output_data: Dict[str, Any],
        confidence: float,
    ) -> Tuple[CaseStatus, Dict[str, Any]]:
        """Process output through guardrails and determine status"""
        preliminary_status = CaseStatus.PROCESSING if confidence > 0.5 else CaseStatus.EXCEPTION

        guardrails_output_data = {
            "case_id": input_data.case_id,
            "status": (
                preliminary_status.value
                if hasattr(preliminary_status, "value")
                else str(preliminary_status)
            ),
            "confidence": confidence,
            "data": output_data,
        }

        output_guardrails_result = self.guardrails.process_output(guardrails_output_data)

        if output_guardrails_result.get("requires_escalation"):
            logger.warning(f"Case {input_data.case_id} requires escalation based on rules")
        if output_guardrails_result.get("requires_approval"):
            logger.warning(f"Case {input_data.case_id} requires manual approval")

        status = self._determine_status_from_guardrails(confidence, output_guardrails_result)
        return status, output_guardrails_result

    def _validate_and_adjust(
        self,
        input_data: StandardizedInput,
        output_data: Dict[str, Any],
        confidence: float,
        status: CaseStatus,
    ) -> Tuple[float, CaseStatus]:
        """Validate output and adjust confidence/status"""
        output_for_validation = {
            "case_id": input_data.case_id,
            "status": status.value if hasattr(status, "value") else str(status),
            "confidence": confidence,
            "data": output_data,
        }

        validation_result = self.validator.validate_all(output_for_validation)

        if not validation_result.get("overall_valid"):
            confidence = max(0.1, confidence - 0.2)  # Never go below 0.1
            if status == CaseStatus.COMPLETED and confidence < 0.8:
                status = CaseStatus.EXCEPTION

        return confidence, status

    def _create_final_output(
        self,
        input_data: StandardizedInput,
        output_data: Dict[str, Any],
        status: CaseStatus,
        confidence: float,
        processing_time: float,
    ) -> OutputSchema:
        """Create final output schema"""
        output = OutputSchema(
            case_id=input_data.case_id,
            status=status,
            confidence=confidence,
            data=output_data,
            timestamp=datetime.now(),
            processing_time=processing_time,
        )

        logger.info(f"Case {input_data.case_id} processed: {status} (confidence: {confidence:.2f})")
        return output

    def _create_error_output(
        self, input_data: StandardizedInput, error: str, processing_time: float
    ) -> OutputSchema:
        """Create error output schema"""
        return OutputSchema(
            case_id=input_data.case_id,
            status=CaseStatus.EXCEPTION,
            confidence=0.1,  # Minimum confidence even for errors
            data={"error": error},
            timestamp=datetime.now(),
            processing_time=processing_time,
        )

    def _generate_rag_question(self, input_data: StandardizedInput) -> str:

        subject = input_data.input_data.get("subject", "")
        body = input_data.input_data.get("body", "")

        if subject:
            return f"What are the rules and processes for: {subject}"
        elif body:

            return "What are the rules and processes related to this request?"
        else:
            return "What are the general business rules and processes?"

    def _execute_plan(self, plan, input_data: StandardizedInput) -> Dict[str, Any]:

        results = {}

        # Handle empty plan
        if not plan or not hasattr(plan, "sub_tasks") or not plan.sub_tasks:
            logger.warning("Plan has no sub_tasks, returning empty execution results")
            return {"step_0": {"success": False, "error": "No tasks in plan"}}

        for sub_task in plan.sub_tasks:
            step = sub_task.get("step", 0)
            tool_name = sub_task.get("tool")
            inputs = sub_task.get("inputs", {})

            inputs["case_id"] = input_data.case_id
            inputs["input_data"] = input_data.input_data

            logger.debug(f"Executing step {step}: {tool_name}")

            tool_result = self.tool_calling.execute_tool(tool_name, inputs)
            results[f"step_{step}"] = tool_result

        # Ensure at least one result
        if not results:
            results["step_0"] = {"success": False, "error": "No tasks executed"}

        return results

    def _build_output(
        self, input_data: StandardizedInput, execution_results: Dict[str, Any], plan
    ) -> Dict[str, Any]:

        output_data = {
            "input": input_data.input_data,
            "execution_results": execution_results,
            "plan": plan.dict() if hasattr(plan, "dict") else plan,
        }

        if execution_results:
            last_step = max(
                execution_results.keys(), key=lambda x: int(x.split("_")[1]) if "_" in x else 0
            )
            last_result = execution_results[last_step]
            if last_result.get("success") and "result" in last_result:
                output_data["result"] = last_result["result"]

        return output_data

    def _calculate_confidence_preliminary(self, execution_results: Dict[str, Any]) -> float:
        """Calculate preliminary confidence based on execution results"""
        # If no execution results, return low but not zero confidence
        if not execution_results:
            return 0.3  # Low confidence but not zero

        total_steps = len(execution_results)
        if total_steps == 0:
            return 0.3

        # Count successful steps
        successful_steps = sum(1 for r in execution_results.values() if r.get("success", False))
        failed_steps = total_steps - successful_steps

        # Calculate base confidence from success rate
        if total_steps > 0:
            success_rate = successful_steps / total_steps
            confidence = success_rate

            # Additional penalty for failed steps
            if failed_steps > 0:
                confidence -= 0.1 * min(failed_steps, 3)  # Cap penalty at 0.3
        else:
            confidence = 0.3

        # Ensure minimum confidence of 0.1 (never completely zero)
        return max(0.1, min(1.0, confidence))

    def _determine_status_from_guardrails(
        self,
        confidence: float,
        guardrails_result: Optional[Dict[str, Any]] = None,
    ) -> CaseStatus:
        """Determine status based on guardrails and confidence"""
        if guardrails_result:
            if guardrails_result.get("requires_escalation"):
                return CaseStatus.EXCEPTION
            if guardrails_result.get("requires_approval"):
                return CaseStatus.EXCEPTION

        if confidence < 0.5:
            return CaseStatus.EXCEPTION
        elif confidence < 0.8:
            return CaseStatus.PROCESSING
        else:
            return CaseStatus.COMPLETED
