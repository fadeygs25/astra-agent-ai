"""Main Agent class - Orchestrates task planning, tool calling, and validation"""

from typing import Dict, Any, Optional
import logging
import time
from datetime import datetime

from ..models.schemas import StandardizedInput, OutputSchema, CaseStatus
from .task_planner import TaskPlanner
from .tool_calling import ToolCalling
from .validator import Validator
from ..rag.rag_system import RAGSystem

logger = logging.getLogger(__name__)


class Agent:
    """Main agent orchestrator with RAG integration"""
    
    def __init__(
        self,
        task_planner: Optional[TaskPlanner] = None,
        tool_calling: Optional[ToolCalling] = None,
        validator: Optional[Validator] = None,
        rag_system: Optional[RAGSystem] = None
    ):
        self.task_planner = task_planner or TaskPlanner()
        self.tool_calling = tool_calling or ToolCalling()
        self.validator = validator or Validator()
        self.rag_system = rag_system
        
        # Set available tools for task planner
        if self.tool_calling:
            tools = self.tool_calling.get_tool_schemas()
            self.task_planner.set_available_tools(tools)
    
    def process(
        self,
        input_data: StandardizedInput,
        context: Optional[Dict[str, Any]] = None,
        use_rag: bool = True
    ) -> OutputSchema:
        """
        Process input through agent pipeline with optional RAG
        
        Returns:
            OutputSchema with processing results
        """
        start_time = time.time()
        
        try:
            logger.info(f"Processing case: {input_data.case_id}")
            
            # 0. Get RAG context if enabled
            rag_context = None
            if use_rag and self.rag_system:
                try:
                    # Generate question from input
                    question = self._generate_rag_question(input_data)
                    rag_result = self.rag_system.query(question, top_k=3)
                    rag_context = f"Knowledge: {rag_result.answer}\nSources: {', '.join(rag_result.sources)}"
                    logger.debug(f"RAG context retrieved: {len(rag_context)} chars")
                except Exception as e:
                    logger.warning(f"RAG query failed: {e}, continuing without RAG")
            
            # 1. Plan task (with RAG context if available)
            plan = self.task_planner.plan_task(
                input_data.input_data,
                context,
                rag_context
            )
            logger.debug(f"Task plan created: {plan.task_id}")
            
            # 2. Execute plan
            execution_results = self._execute_plan(plan, input_data)
            
            # 3. Build output
            output_data = self._build_output(
                input_data,
                execution_results,
                plan
            )
            
            # 4. Validate output
            validation_result = self.validator.validate_all(output_data.dict())
            
            # 5. Calculate confidence
            confidence = self._calculate_confidence(execution_results, validation_result)
            
            # 6. Determine status
            status = self._determine_status(validation_result, confidence)
            
            # 7. Create final output
            processing_time = time.time() - start_time
            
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
            # Return error output
            return OutputSchema(
                case_id=input_data.case_id,
                status=CaseStatus.EXCEPTION,
                confidence=0.0,
                data={"error": str(e)},
                timestamp=datetime.now(),
                processing_time=time.time() - start_time
            )
    
    def _generate_rag_question(self, input_data: StandardizedInput) -> str:
        """Generate question for RAG from input"""
        # Simple extraction - can be improved
        subject = input_data.input_data.get("subject", "")
        body = input_data.input_data.get("body", "")
        
        if subject:
            return f"What are the rules and processes for: {subject}"
        elif body:
            # Extract key terms from body
            return f"What are the rules and processes related to this request?"
        else:
            return "What are the general business rules and processes?"
    
    def _execute_plan(
        self,
        plan,
        input_data: StandardizedInput
    ) -> Dict[str, Any]:
        """Execute task plan"""
        results = {}
        
        for sub_task in plan.sub_tasks:
            step = sub_task.get("step", 0)
            tool_name = sub_task.get("tool")
            inputs = sub_task.get("inputs", {})
            
            # Add input_data to tool inputs
            inputs["case_id"] = input_data.case_id
            inputs["input_data"] = input_data.input_data
            
            logger.debug(f"Executing step {step}: {tool_name}")
            
            # Execute tool
            tool_result = self.tool_calling.execute_tool(tool_name, inputs)
            results[f"step_{step}"] = tool_result
        
        return results
    
    def _build_output(
        self,
        input_data: StandardizedInput,
        execution_results: Dict[str, Any],
        plan
    ) -> Dict[str, Any]:
        """Build output from execution results"""
        # Combine all step results
        output_data = {
            "input": input_data.input_data,
            "execution_results": execution_results,
            "plan": plan.dict() if hasattr(plan, 'dict') else plan
        }
        
        # Extract final result from last step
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
        """Calculate confidence score"""
        # Base confidence
        confidence = 1.0
        
        # Reduce confidence based on validation
        if not validation_result.get("schema_valid"):
            confidence -= 0.3
        
        if not validation_result.get("business_rules_valid"):
            confidence -= 0.2
        
        if not validation_result.get("data_quality_valid"):
            confidence -= 0.1
        
        # Reduce confidence if any step failed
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
        confidence: float
    ) -> CaseStatus:
        """Determine case status"""
        if not validation_result.get("overall_valid"):
            return CaseStatus.EXCEPTION
        
        if confidence < 0.8:
            return CaseStatus.EXCEPTION
        
        return CaseStatus.COMPLETED
