"""Integration module - CRM/ERP and external systems"""

from .crm_integration import CRMIntegration
from .erp_integration import ERPIntegration
from .integration_manager import IntegrationManager

__all__ = [
    "CRMIntegration",
    "ERPIntegration",
    "IntegrationManager",
]

