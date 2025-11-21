"""CRM Integration - Connect to CRM systems"""

from typing import Dict, Any, Optional, List
import logging
import requests
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class CRMIntegration(ABC):
    """Base class for CRM integrations"""
    
    @abstractmethod
    def create_record(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new record in CRM"""
        pass
    
    @abstractmethod
    def update_record(self, record_id: str, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing record"""
        pass
    
    @abstractmethod
    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        pass
    
    @abstractmethod
    def search_records(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search records"""
        pass


class SalesforceIntegration(CRMIntegration):
    """Salesforce CRM integration"""
    
    def __init__(
        self,
        instance_url: str,
        access_token: str,
        api_version: str = "v57.0"
    ):
        self.instance_url = instance_url.rstrip('/')
        self.access_token = access_token
        self.api_version = api_version
        self.base_url = f"{self.instance_url}/services/data/{self.api_version}"
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def create_record(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new record in Salesforce"""
        object_type = record_data.get("object_type", "Case")
        data = record_data.get("data", {})
        
        try:
            url = f"{self.base_url}/sobjects/{object_type}"
            response = requests.post(url, json=data, headers=self.headers)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Created {object_type} record: {result.get('id')}")
            return {
                "success": True,
                "record_id": result.get("id"),
                "result": result
            }
        except Exception as e:
            logger.error(f"Error creating Salesforce record: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def update_record(self, record_id: str, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing record"""
        object_type = record_data.get("object_type", "Case")
        data = record_data.get("data", {})
        
        try:
            url = f"{self.base_url}/sobjects/{object_type}/{record_id}"
            response = requests.patch(url, json=data, headers=self.headers)
            response.raise_for_status()
            
            logger.info(f"Updated {object_type} record: {record_id}")
            return {
                "success": True,
                "record_id": record_id
            }
        except Exception as e:
            logger.error(f"Error updating Salesforce record: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        # Need object type, so this is simplified
        # In real implementation, you'd need to know the object type
        return None
    
    def search_records(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search records using SOQL"""
        soql = query.get("soql", "")
        
        try:
            url = f"{self.base_url}/query"
            params = {"q": soql}
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            result = response.json()
            return result.get("records", [])
        except Exception as e:
            logger.error(f"Error searching Salesforce records: {e}")
            return []


class HubSpotIntegration(CRMIntegration):
    """HubSpot CRM integration"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.hubapi.com"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def create_record(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new record in HubSpot"""
        object_type = record_data.get("object_type", "contacts")
        data = record_data.get("data", {})
        
        try:
            url = f"{self.base_url}/crm/v3/objects/{object_type}"
            response = requests.post(url, json={"properties": data}, headers=self.headers)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Created HubSpot {object_type} record: {result.get('id')}")
            return {
                "success": True,
                "record_id": result.get("id"),
                "result": result
            }
        except Exception as e:
            logger.error(f"Error creating HubSpot record: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def update_record(self, record_id: str, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing record"""
        object_type = record_data.get("object_type", "contacts")
        data = record_data.get("data", {})
        
        try:
            url = f"{self.base_url}/crm/v3/objects/{object_type}/{record_id}"
            response = requests.patch(url, json={"properties": data}, headers=self.headers)
            response.raise_for_status()
            
            logger.info(f"Updated HubSpot {object_type} record: {record_id}")
            return {
                "success": True,
                "record_id": record_id
            }
        except Exception as e:
            logger.error(f"Error updating HubSpot record: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        # Simplified - would need object type
        return None
    
    def search_records(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search records"""
        # HubSpot search API
        return []


class SandboxCRMIntegration(CRMIntegration):
    """Sandbox CRM for testing - In-memory storage"""
    
    def __init__(self):
        self.records: Dict[str, List[Dict[str, Any]]] = {}
        logger.info("Initialized Sandbox CRM (in-memory)")
    
    def create_record(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new record in sandbox"""
        object_type = record_data.get("object_type", "Case")
        data = record_data.get("data", {})
        
        if object_type not in self.records:
            self.records[object_type] = []
        
        record = {
            "id": f"{object_type}_{len(self.records[object_type]) + 1}",
            **data
        }
        self.records[object_type].append(record)
        
        logger.info(f"Created sandbox {object_type} record: {record['id']}")
        return {
            "success": True,
            "record_id": record["id"],
            "result": record
        }
    
    def update_record(self, record_id: str, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing record"""
        object_type = record_data.get("object_type", "Case")
        data = record_data.get("data", {})
        
        if object_type not in self.records:
            return {"success": False, "error": "Object type not found"}
        
        for record in self.records[object_type]:
            if record["id"] == record_id:
                record.update(data)
                logger.info(f"Updated sandbox {object_type} record: {record_id}")
                return {
                    "success": True,
                    "record_id": record_id
                }
        
        return {"success": False, "error": "Record not found"}
    
    def get_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        for object_type, records in self.records.items():
            for record in records:
                if record["id"] == record_id:
                    return record
        return None
    
    def search_records(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search records"""
        object_type = query.get("object_type", "Case")
        filters = query.get("filters", {})
        
        if object_type not in self.records:
            return []
        
        results = self.records[object_type]
        
        # Apply filters
        for key, value in filters.items():
            results = [r for r in results if r.get(key) == value]
        
        return results

