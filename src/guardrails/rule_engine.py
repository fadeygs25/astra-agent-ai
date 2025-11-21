from typing import Dict, Any, List, Callable, Optional
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

class Rule(ABC):

    def __init__(self, name: str, condition: Callable, action: str, priority: int = 0):
        self.name = name
        self.condition = condition
        self.action = action
        self.priority = priority

    def evaluate(self, data: Dict[str, Any]) -> bool:

        try:
            return self.condition(data)
        except Exception as e:
            logger.error(f"Error evaluating rule {self.name}: {e}")
            return False

class RuleEngine:

    def __init__(self):
        self.rules: List[Rule] = []
        self._init_default_rules()

    def _init_default_rules(self):
        """Initialize default rules for common business scenarios"""
        
        self.add_rule(
            Rule(
                name="reject_missing_critical_fields",
                condition=lambda d: not all(k in d for k in ["case_id"]),
                action="reject",
                priority=10
            )
        )

        self.add_rule(
            Rule(
                name="auto_approve_small_amount",
                condition=lambda d: (
                    d.get("amount", 0) < 1000 and 
                    d.get("confidence", 0) >= 0.9 and
                    d.get("status") != "exception"
                ),
                action="approve",
                priority=5
            )
        )

        self.add_rule(
            Rule(
                name="auto_approve_high_confidence",
                condition=lambda d: (
                    d.get("confidence", 0) >= 0.95 and
                    d.get("status") != "exception" and
                    d.get("amount", 0) < 5000
                ),
                action="approve",
                priority=4
            )
        )

        self.add_rule(
            Rule(
                name="escalate_large_amount",
                condition=lambda d: d.get("amount", 0) > 10000,
                action="escalate",
                priority=8
            )
        )

        self.add_rule(
            Rule(
                name="escalate_low_confidence",
                condition=lambda d: d.get("confidence", 0) < 0.7,
                action="escalate",
                priority=7
            )
        )

        self.add_rule(
            Rule(
                name="escalate_exception_status",
                condition=lambda d: d.get("status") == "exception",
                action="escalate",
                priority=9
            )
        )

        self.add_rule(
            Rule(
                name="reject_negative_amount",
                condition=lambda d: d.get("amount", 0) < 0,
                action="reject",
                priority=6
            )
        )

        self.add_rule(
            Rule(
                name="reject_invalid_confidence",
                condition=lambda d: not (0 <= d.get("confidence", -1) <= 1),
                action="reject",
                priority=6
            )
        )

    def add_rule(self, rule: Rule):

        self.rules.append(rule)

        self.rules.sort(key=lambda r: r.priority, reverse=True)
        logger.info(f"Added rule: {rule.name}")

    def evaluate(self, data: Dict[str, Any]) -> Dict[str, Any]:

        matched_rules = []

        for rule in self.rules:
            if rule.evaluate(data):
                matched_rules.append({
                    "rule": rule.name,
                    "action": rule.action,
                    "priority": rule.priority
                })

                if rule.action in ["reject", "escalate"]:
                    return {
                        "action": rule.action,
                        "rule": rule.name,
                        "matched_rules": matched_rules
                    }

        if any(r["action"] == "approve" for r in matched_rules):
            return {
                "action": "approve",
                "rule": next(r["rule"] for r in matched_rules if r["action"] == "approve"),
                "matched_rules": matched_rules
            }

        return {
            "action": "pending",
            "rule": None,
            "matched_rules": matched_rules
        }
