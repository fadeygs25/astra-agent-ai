"""CRM Tools for agent"""

from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


def create_crm_record_tool(integration_manager):
    """Create CRM record tool"""
    def create_crm_record(input_data: dict) -> dict:
        """Create a record in CRM system"""
        case_id = input_data.get("case_id")
        object_type = input_data.get("object_type", "Case")
        data = input_data.get("data", {})
        
        logger.info(f"Creating CRM {object_type} record for case {case_id}")
        
        result = integration_manager.create_crm_record(object_type, data)
        
        return {
            "success": result.get("success", False),
            "record_id": result.get("record_id"),
            "result": result
        }
    
    return create_crm_record


def update_crm_record_tool(integration_manager):
    """Update CRM record tool"""
    def update_crm_record(input_data: dict) -> dict:
        """Update a record in CRM system"""
        record_id = input_data.get("record_id")
        object_type = input_data.get("object_type", "Case")
        data = input_data.get("data", {})
        
        logger.info(f"Updating CRM {object_type} record {record_id}")
        
        result = integration_manager.update_crm_record(record_id, object_type, data)
        
        return {
            "success": result.get("success", False),
            "result": result
        }
    
    return update_crm_record


def search_crm_records_tool(integration_manager):
    """Search CRM records tool"""
    def search_crm_records(input_data: dict) -> dict:
        """Search records in CRM system"""
        object_type = input_data.get("object_type", "Case")
        filters = input_data.get("filters", {})
        
        logger.info(f"Searching CRM {object_type} records with filters: {filters}")
        
        records = integration_manager.search_crm_records(object_type, filters)
        
        return {
            "success": True,
            "count": len(records),
            "records": records
        }
    
    return search_crm_records

