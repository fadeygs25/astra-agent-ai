"""Rule-based approval engine"""

from typing import Dict, Any, List, Callable, Optional
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class Rule(ABC):
    """Base rule class"""
    
    def __init__(self, name: str, condition: Callable, action: str, priority: int = 0):
        self.name = name
        self.condition = condition
        self.action = action  # "approve", "reject", "escalate"
        self.priority = priority
    
    def evaluate(self, data: Dict[str, Any]) -> bool:
        """Evaluate rule condition"""
        try:
            return self.condition(data)
        except Exception as e:
            logger.error(f"Error evaluating rule {self.name}: {e}")
            return False


class RuleEngine:
    """Rule engine for business rules"""
    
    def __init__(self):
        self.rules: List[Rule] = []
        self._init_default_rules()
    
    def _init_default_rules(self):
        """Initialize default rules"""
        # Example: Auto-approve small amounts
        self.add_rule(
            Rule(
                name="auto_approve_small_amount",
                condition=lambda d: d.get("amount", 0) < 1000,
                action="approve",
                priority=1
            )
        )
        
        # Example: Reject if missing required fields
        self.add_rule(
            Rule(
                name="reject_missing_fields",
                condition=lambda d: not all(k in d for k in ["name", "amount"]),
                action="reject",
                priority=2
            )
        )
        
        # Example: Escalate large amounts
        self.add_rule(
            Rule(
                name="escalate_large_amount",
                condition=lambda d: d.get("amount", 0) > 10000,
                action="escalate",
                priority=1
            )
        )
    
    def add_rule(self, rule: Rule):
        """Add a rule"""
        self.rules.append(rule)
        # Sort by priority (higher priority first)
        self.rules.sort(key=lambda r: r.priority, reverse=True)
        logger.info(f"Added rule: {rule.name}")
    
    def evaluate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate all rules"""
        matched_rules = []
        
        for rule in self.rules:
            if rule.evaluate(data):
                matched_rules.append({
                    "rule": rule.name,
                    "action": rule.action,
                    "priority": rule.priority
                })
                
                # If reject or escalate, return immediately
                if rule.action in ["reject", "escalate"]:
                    return {
                        "action": rule.action,
                        "rule": rule.name,
                        "matched_rules": matched_rules
                    }
        
        # If approve rule matched, approve
        if any(r["action"] == "approve" for r in matched_rules):
            return {
                "action": "approve",
                "rule": next(r["rule"] for r in matched_rules if r["action"] == "approve"),
                "matched_rules": matched_rules
            }
        
        # Default: pending
        return {
            "action": "pending",
            "rule": None,
            "matched_rules": matched_rules
        }

