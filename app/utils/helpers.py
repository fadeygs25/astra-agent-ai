"""
Helper utilities
"""
from typing import Any, Dict
import json


def json_serializer(obj: Any) -> str:
    """JSON serializer for objects not serializable by default json code"""
    if hasattr(obj, 'isoformat'):
        return obj.isoformat()
    elif hasattr(obj, '__dict__'):
        return obj.__dict__
    raise TypeError(f"Type {type(obj)} not serializable")


def safe_json_loads(data: str, default: Any = None) -> Any:
    """Safely parse JSON string"""
    try:
        return json.loads(data)
    except (json.JSONDecodeError, TypeError):
        return default


def dict_to_json_string(data: Dict[str, Any]) -> str:
    """Convert dictionary to JSON string"""
    return json.dumps(data, default=json_serializer)


