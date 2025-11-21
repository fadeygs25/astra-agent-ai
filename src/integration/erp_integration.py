"""ERP Integration - Connect to ERP systems"""

from typing import Dict, Any, Optional, List
import logging
import requests
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class ERPIntegration(ABC):
    """Base class for ERP integrations"""
    
    @abstractmethod
    def create_transaction(self, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new transaction"""
        pass
    
    @abstractmethod
    def get_invoice(self, invoice_id: str) -> Optional[Dict[str, Any]]:
        """Get invoice by ID"""
        pass
    
    @abstractmethod
    def update_order(self, order_id: str, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an order"""
        pass


class SandboxERPIntegration(ERPIntegration):
    """Sandbox ERP for testing - In-memory storage"""
    
    def __init__(self):
        self.transactions: List[Dict[str, Any]] = []
        self.invoices: Dict[str, Dict[str, Any]] = {}
        self.orders: Dict[str, Dict[str, Any]] = {}
        logger.info("Initialized Sandbox ERP (in-memory)")
    
    def create_transaction(self, transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new transaction"""
        transaction = {
            "id": f"TXN_{len(self.transactions) + 1}",
            "status": "pending",
            **transaction_data
        }
        self.transactions.append(transaction)
        
        logger.info(f"Created sandbox transaction: {transaction['id']}")
        return {
            "success": True,
            "transaction_id": transaction["id"],
            "result": transaction
        }
    
    def get_invoice(self, invoice_id: str) -> Optional[Dict[str, Any]]:
        """Get invoice by ID"""
        return self.invoices.get(invoice_id)
    
    def update_order(self, order_id: str, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an order"""
        if order_id not in self.orders:
            return {"success": False, "error": "Order not found"}
        
        self.orders[order_id].update(order_data)
        logger.info(f"Updated sandbox order: {order_id}")
        return {
            "success": True,
            "order_id": order_id
        }

