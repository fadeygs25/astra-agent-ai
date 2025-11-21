"""Integration Manager - Manage all external system integrations"""

from typing import Dict, Any, Optional
import logging

from .crm_integration import CRMIntegration, SandboxCRMIntegration
from .erp_integration import ERPIntegration, SandboxERPIntegration
from ..config.settings import settings

logger = logging.getLogger(__name__)


class IntegrationManager:
    """Manages all external system integrations"""
    
    def __init__(
        self,
        crm: Optional[CRMIntegration] = None,
        erp: Optional[ERPIntegration] = None
    ):
        # Initialize CRM (default to sandbox for testing)
        self.crm = crm or SandboxCRMIntegration()
        
        # Initialize ERP (default to sandbox for testing)
        self.erp = erp or SandboxERPIntegration()
        
        logger.info("Integration Manager initialized")
    
    def create_crm_record(
        self,
        object_type: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a record in CRM"""
        try:
            record_data = {
                "object_type": object_type,
                "data": data
            }
            return self.crm.create_record(record_data)
        except Exception as e:
            logger.error(f"Error creating CRM record: {e}")
            return {"success": False, "error": str(e)}
    
    def update_crm_record(
        self,
        record_id: str,
        object_type: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update a record in CRM"""
        try:
            record_data = {
                "object_type": object_type,
                "data": data
            }
            return self.crm.update_record(record_id, record_data)
        except Exception as e:
            logger.error(f"Error updating CRM record: {e}")
            return {"success": False, "error": str(e)}
    
    def search_crm_records(
        self,
        object_type: str,
        filters: Dict[str, Any]
    ) -> list:
        """Search records in CRM"""
        try:
            query = {
                "object_type": object_type,
                "filters": filters
            }
            return self.crm.search_records(query)
        except Exception as e:
            logger.error(f"Error searching CRM records: {e}")
            return []
    
    def create_erp_transaction(
        self,
        transaction_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a transaction in ERP"""
        try:
            return self.erp.create_transaction(transaction_data)
        except Exception as e:
            logger.error(f"Error creating ERP transaction: {e}")
            return {"success": False, "error": str(e)}
    
    def get_erp_invoice(self, invoice_id: str) -> Optional[Dict[str, Any]]:
        """Get invoice from ERP"""
        try:
            return self.erp.get_invoice(invoice_id)
        except Exception as e:
            logger.error(f"Error getting ERP invoice: {e}")
            return None
    
    def update_erp_order(
        self,
        order_id: str,
        order_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update an order in ERP"""
        try:
            return self.erp.update_order(order_id, order_data)
        except Exception as e:
            logger.error(f"Error updating ERP order: {e}")
            return {"success": False, "error": str(e)}

