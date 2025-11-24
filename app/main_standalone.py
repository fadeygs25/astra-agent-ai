import logging
import sys
from pathlib import Path

from app.schemas import InputSource, StandardizedInput
from app.services.agent.agent import Agent
from app.services.agent.tool_calling import ToolCalling
from app.services.agent.tools.crm_tools import (
    create_crm_record_tool,
    search_crm_records_tool,
    update_crm_record_tool,
)
from app.services.exception.exception_handler import ExceptionHandler
from app.services.guardrails.guardrails_pipeline import GuardrailsPipeline
from app.services.ingestion.ingestion_manager import IngestionManager
from app.services.integration.integration_manager import IntegrationManager
from app.services.rag.rag_system import RAGSystem

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("logs/astra_agent.log"), logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)

logger.info("Astra Agent AI - Starting...")


def create_sample_tools(tool_calling: ToolCalling, integration_manager: IntegrationManager):

    def extract_data(input_data: dict) -> dict:

        return {"extracted": True, "fields": list(input_data.keys())}

    def validate_data(input_data: dict) -> dict:

        return {"valid": True, "checks": ["format", "required_fields"]}

    def process_data(input_data: dict) -> dict:

        return {"processed": True, "result": "Processing complete"}

    tool_calling.register_function(
        name="extract_data", description="Extract structured data from input", func=extract_data
    )

    tool_calling.register_function(
        name="validate_data", description="Validate input data", func=validate_data
    )

    tool_calling.register_function(
        name="process_data", description="Process data", func=process_data
    )

    tool_calling.register_function(
        name="create_crm_record",
        description="Create a new record in CRM system (Case, Contact, etc.)",
        func=create_crm_record_tool(integration_manager),
        schema={
            "type": "object",
            "properties": {
                "object_type": {
                    "type": "string",
                    "description": "CRM object type (Case, Contact, etc.)",
                },
                "data": {"type": "object", "description": "Record data"},
            },
            "required": ["object_type", "data"],
        },
    )

    tool_calling.register_function(
        name="update_crm_record",
        description="Update an existing record in CRM system",
        func=update_crm_record_tool(integration_manager),
        schema={
            "type": "object",
            "properties": {
                "record_id": {"type": "string", "description": "Record ID to update"},
                "object_type": {"type": "string", "description": "CRM object type"},
                "data": {"type": "object", "description": "Updated data"},
            },
            "required": ["record_id", "object_type", "data"],
        },
    )

    tool_calling.register_function(
        name="search_crm_records",
        description="Search records in CRM system",
        func=search_crm_records_tool(integration_manager),
        schema={
            "type": "object",
            "properties": {
                "object_type": {"type": "string", "description": "CRM object type"},
                "filters": {"type": "object", "description": "Search filters"},
            },
            "required": ["object_type"],
        },
    )


def main():

    try:

        logger.info("Initializing components...")

        ingestion_manager = IngestionManager()
        logger.info("Ingestion manager initialized with %s", ingestion_manager.__class__.__name__)

        integration_manager = IntegrationManager()
        tool_calling = ToolCalling()
        create_sample_tools(tool_calling, integration_manager)

        rag_system = RAGSystem()
        guardrails = GuardrailsPipeline()
        agent = Agent(tool_calling=tool_calling, rag_system=rag_system, guardrails=guardrails)
        exception_handler = ExceptionHandler()

        logger.info("Components initialized")

        logger.info("Processing sample input...")

        sample_input = StandardizedInput(
            case_id="test_case_001",
            source=InputSource.API,
            input_data={
                "subject": "Claim Request",
                "body": "I need to file a claim for damage",
                "amount": 500,
                "claim_type": "property_damage",
            },
            metadata={},
        )

        output = agent.process(sample_input, use_rag=True)

        logger.info("Processing complete:")
        logger.info("  Case ID: %s", output.case_id)
        logger.info("  Status: %s", output.status)
        logger.info("  Confidence: %.2f", output.confidence)
        logger.info("  Processing Time: %.2fs", output.processing_time)

        if "guardrails" in output.data:
            guardrails_info = output.data["guardrails"]
            logger.info("Guardrails Results:")
            if guardrails_info.get("input", {}).get("pii_detected"):
                logger.info(
                    "  PII Detected: %d entities",
                    len(guardrails_info["input"].get("pii_entities", [])),
                )
            if guardrails_info.get("output"):
                output_guard = guardrails_info["output"]
                logger.info("  Schema Valid: %s", output_guard.get("schema_valid", False))
                logger.info(
                    "  Rule Action: %s",
                    output_guard.get("rule_evaluation", {}).get("action", "N/A"),
                )
                logger.info("  Approved: %s", output_guard.get("approved", False))
                if output_guard.get("requires_escalation"):
                    logger.warning("  ⚠️  Requires Escalation")
                if output_guard.get("requires_approval"):
                    logger.warning("  ⚠️  Requires Manual Approval")

        validation_result = agent.validator.validate_all(output.dict())
        exceptions = exception_handler.detect_and_store(
            case_data=sample_input.dict(),
            output_data=output.dict(),
            validation_result=validation_result,
        )

        if exceptions:
            logger.warning("Found %d exceptions", len(exceptions))
            for exc in exceptions:
                logger.warning("  - %s: %s", exc.exception_type, exc.message)
        else:
            logger.info("No exceptions detected")

        logger.info("Demo complete!")

    except Exception as e:
        logger.error(f"Error in main: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":

    Path("logs").mkdir(exist_ok=True)

    main()
