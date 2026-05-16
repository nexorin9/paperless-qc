"""Rule Engine Module for Paperless QC.

Provides rule-based validation for medical record fields:
- Admission/discharge date validation
- Record ID format validation
- Required fields presence validation
- Extensible rule registration mechanism
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
import re


@dataclass
class ValidationResult:
    """Result of a rule validation."""
    rule_name: str
    passed: bool
    message: str
    severity: str = "error"  # error, warning, info


@dataclass
class Rule:
    """A validation rule."""
    name: str
    description: str
    validate_fn: Callable[[Dict[str, Any]], Optional[str]]
    severity: str = "error"

    def execute(self, record: Dict[str, Any]) -> ValidationResult:
        """Execute rule on a record.

        Args:
            record: Record dictionary to validate

        Returns:
            ValidationResult with pass/fail and message
        """
        error_msg = self.validate_fn(record)
        if error_msg is None:
            return ValidationResult(
                rule_name=self.name,
                passed=True,
                message=f"Rule '{self.name}' passed",
                severity=self.severity,
            )
        else:
            return ValidationResult(
                rule_name=self.name,
                passed=False,
                message=error_msg,
                severity=self.severity,
            )


class RuleEngine:
    """Rule engine for record validation."""

    def __init__(self):
        """Initialize rule engine with default rules."""
        self._rules: Dict[str, Rule] = {}
        self._register_default_rules()

    def _register_default_rules(self):
        """Register default validation rules."""
        self.register_rule(admission_before_discharge_rule())
        self.register_rule(record_id_format_rule())
        self.register_rule(required_fields_present_rule())

    def register_rule(self, rule: Rule):
        """Register a new rule.

        Args:
            rule: Rule instance to register
        """
        self._rules[rule.name] = rule

    def unregister_rule(self, rule_name: str):
        """Unregister a rule by name.

        Args:
            rule_name: Name of rule to remove
        """
        if rule_name in self._rules:
            del self._rules[rule_name]

    def get_rule(self, rule_name: str) -> Optional[Rule]:
        """Get a rule by name.

        Args:
            rule_name: Name of rule

        Returns:
            Rule instance or None
        """
        return self._rules.get(rule_name)

    def list_rules(self) -> List[str]:
        """List all registered rule names."""
        return list(self._rules.keys())

    def validate_record(self, record: Dict[str, Any]) -> List[ValidationResult]:
        """Validate a record against all registered rules.

        Args:
            record: Record dictionary to validate

        Returns:
            List of ValidationResults (one per rule)
        """
        results = []
        for rule_name, rule in self._rules.items():
            result = rule.execute(record)
            results.append(result)
        return results

    def validate_record_errors_only(
        self,
        record: Dict[str, Any]
    ) -> List[ValidationResult]:
        """Validate record, returning only failures.

        Args:
            record: Record dictionary to validate

        Returns:
            List of ValidationResults for failed rules
        """
        all_results = self.validate_record(record)
        return [r for r in all_results if not r.passed]


def admission_before_discharge_rule() -> Rule:
    """Create admission before discharge date rule.

    Validates that admission_date <= discharge_date.

    Returns:
        Rule instance
    """
    def validate(record: Dict[str, Any]) -> Optional[str]:
        admission = record.get('admission_date') or record.get('入院日期')
        discharge = record.get('discharge_date') or record.get('出院日期')

        if admission is None or discharge is None:
            return None  # Skip if dates not present

        # Parse dates if they're strings
        if isinstance(admission, str):
            try:
                admission = datetime.fromisoformat(admission.replace('/', '-'))
            except ValueError:
                return "入院日期格式无效"

        if isinstance(discharge, str):
            try:
                discharge = datetime.fromisoformat(discharge.replace('/', '-'))
            except ValueError:
                return "出院日期格式无效"

        if admission > discharge:
            return f"入院日期（{admission.strftime('%Y-%m-%d')}）晚于出院日期（{discharge.strftime('%Y-%m-%d')}）"

        return None

    return Rule(
        name="admission_before_discharge",
        description="验证入院日期不晚于出院日期",
        validate_fn=validate,
        severity="error",
    )


def record_id_format_rule() -> Rule:
    """Create record ID format rule.

    Validates record ID follows expected pattern (alphanumeric, 6-20 chars).

    Returns:
        Rule instance
    """
    def validate(record: Dict[str, Any]) -> Optional[str]:
        record_id = record.get('record_id') or record.get('病案号') or record.get('病案号ID')

        if record_id is None:
            return None  # Skip if not present

        record_id_str = str(record_id)

        # Check length
        if len(record_id_str) < 6:
            return f"病案号（{record_id_str}）长度不足6位"

        if len(record_id_str) > 20:
            return f"病案号（{record_id_str}）长度超过20位"

        # Check alphanumeric (allowing Chinese chars for compatibility)
        if not re.match(r'^[\w\u4e00-\u9fa5]+$', record_id_str):
            return f"病案号（{record_id_str}）包含非法字符"

        return None

    return Rule(
        name="record_id_format",
        description="验证病案号格式（6-20位字母数字）",
        validate_fn=validate,
        severity="error",
    )


def required_fields_present_rule() -> Rule:
    """Create required fields presence rule.

    Validates that essential fields are not empty/None.

    Returns:
        Rule instance
    """
    required_fields = [
        '病案号', '患者姓名', '入院日期', '出院日期',
    ]

    def validate(record: Dict[str, Any]) -> Optional[str]:
        missing = []
        for field_name in required_fields:
            value = record.get(field_name)
            if value is None or (isinstance(value, str) and value.strip() == ''):
                missing.append(field_name)

        if missing:
            return f"缺少必填字段：{', '.join(missing)}"

        return None

    return Rule(
        name="required_fields_present",
        description="验证必填字段均已填写",
        validate_fn=validate,
        severity="error",
    )


def create_custom_rule(
    name: str,
    description: str,
    validate_fn: Callable[[Dict[str, Any]], Optional[str]],
    severity: str = "error"
) -> Rule:
    """Factory function to create custom rules.

    Args:
        name: Rule name
        description: Rule description
        validate_fn: Validation function that returns error message or None
        severity: Severity level (error, warning, info)

    Returns:
        Rule instance
    """
    return Rule(
        name=name,
        description=description,
        validate_fn=validate_fn,
        severity=severity,
    )