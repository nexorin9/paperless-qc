"""Tests for Rule Engine Module"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from rule_engine import (
    RuleEngine,
    ValidationResult,
    Rule,
    admission_before_discharge_rule,
    record_id_format_rule,
    required_fields_present_rule,
    create_custom_rule,
)


def test_rule_engine_init():
    """Test rule engine initialization"""
    engine = RuleEngine()
    assert len(engine.list_rules()) > 0, "Default rules should be registered"


def test_admission_before_discharge_valid():
    """Test admission before discharge rule with valid data"""
    rule = admission_before_discharge_rule()
    record = {
        'admission_date': datetime(2025, 1, 15, 8, 0),
        'discharge_date': datetime(2025, 1, 22, 14, 0),
    }
    result = rule.execute(record)
    assert result.passed is True


def test_admission_before_discharge_invalid():
    """Test admission before discharge rule with invalid data"""
    rule = admission_before_discharge_rule()
    record = {
        'admission_date': datetime(2025, 1, 22),
        'discharge_date': datetime(2025, 1, 15),
    }
    result = rule.execute(record)
    assert result.passed is False
    assert "入院日期" in result.message and "晚于" in result.message


def test_admission_before_discharge_string_dates():
    """Test admission before discharge with string dates"""
    rule = admission_before_discharge_rule()
    record = {
        'admission_date': '2025-01-15',
        'discharge_date': '2025-01-22',
    }
    result = rule.execute(record)
    assert result.passed is True


def test_admission_before_discharge_invalid_string():
    """Test admission before discharge with invalid string dates"""
    rule = admission_before_discharge_rule()
    record = {
        'admission_date': '2025/01/22',
        'discharge_date': '2025/01/15',
    }
    result = rule.execute(record)
    assert result.passed is False


def test_admission_before_discharge_missing_dates():
    """Test admission before discharge with missing dates (should pass - optional)"""
    rule = admission_before_discharge_rule()
    record = {}
    result = rule.execute(record)
    assert result.passed is True  # Missing is skipped


def test_record_id_format_valid():
    """Test record ID format rule with valid data"""
    rule = record_id_format_rule()
    record = {'record_id': 'A123456'}
    result = rule.execute(record)
    assert result.passed is True


def test_record_id_format_valid_chinese():
    """Test record ID format rule with Chinese chars"""
    rule = record_id_format_rule()
    record = {'病案号': '病案123456'}
    result = rule.execute(record)
    assert result.passed is True


def test_record_id_format_too_short():
    """Test record ID format rule with too short ID"""
    rule = record_id_format_rule()
    record = {'record_id': 'A123'}
    result = rule.execute(record)
    assert result.passed is False
    assert "长度不足" in result.message


def test_record_id_format_too_long():
    """Test record ID format rule with too long ID"""
    rule = record_id_format_rule()
    record = {'record_id': 'A' * 25}
    result = rule.execute(record)
    assert result.passed is False
    assert "长度超过" in result.message


def test_record_id_format_invalid_chars():
    """Test record ID format rule with invalid characters"""
    rule = record_id_format_rule()
    record = {'record_id': 'A123456!@#'}
    result = rule.execute(record)
    assert result.passed is False
    assert "非法字符" in result.message


def test_record_id_format_missing():
    """Test record ID format with missing field (should pass - optional)"""
    rule = record_id_format_rule()
    record = {}
    result = rule.execute(record)
    assert result.passed is True  # Missing is skipped


def test_required_fields_present_all_present():
    """Test required fields with all present"""
    rule = required_fields_present_rule()
    record = {
        '病案号': 'A123456',
        '患者姓名': '张三',
        '入院日期': '2025-01-15',
        '出院日期': '2025-01-22',
    }
    result = rule.execute(record)
    assert result.passed is True


def test_required_fields_present_missing():
    """Test required fields with missing fields"""
    rule = required_fields_present_rule()
    record = {
        '病案号': 'A123456',
    }
    result = rule.execute(record)
    assert result.passed is False
    assert "缺少必填字段" in result.message


def test_required_fields_present_empty_string():
    """Test required fields with empty string values"""
    rule = required_fields_present_rule()
    record = {
        '病案号': '   ',
        '患者姓名': '',
        '入院日期': None,
        '出院日期': '2025-01-22',
    }
    result = rule.execute(record)
    assert result.passed is False


def test_rule_engine_register_rule():
    """Test registering a new rule"""
    engine = RuleEngine()
    initial_count = len(engine.list_rules())

    custom_rule = create_custom_rule(
        name="test_custom",
        description="Test rule",
        validate_fn=lambda r: None if r.get('value') else "value required",
    )
    engine.register_rule(custom_rule)

    assert len(engine.list_rules()) == initial_count + 1
    assert engine.get_rule("test_custom") is not None


def test_rule_engine_unregister_rule():
    """Test unregistering a rule"""
    engine = RuleEngine()
    custom_rule = create_custom_rule(
        name="to_remove",
        description="To be removed",
        validate_fn=lambda r: None,
    )
    engine.register_rule(custom_rule)
    assert engine.get_rule("to_remove") is not None

    engine.unregister_rule("to_remove")
    assert engine.get_rule("to_remove") is None


def test_rule_engine_validate_record():
    """Test validating a record with all rules"""
    engine = RuleEngine()
    record = {
        '病案号': 'A123456',
        '患者姓名': '李四',
        '入院日期': '2025-01-15',
        '出院日期': '2025-01-22',
    }
    results = engine.validate_record(record)

    assert len(results) > 0
    # All should pass for valid record
    failed = [r for r in results if not r.passed]
    assert len(failed) == 0


def test_rule_engine_validate_record_errors_only():
    """Test validating a record and filtering errors only"""
    engine = RuleEngine()
    record = {
        '病案号': 'A12',  # Too short
    }
    results = engine.validate_record_errors_only(record)

    assert len(results) > 0
    # All returned should be failures
    for r in results:
        assert r.passed is False


def test_validation_result_dataclass():
    """Test ValidationResult dataclass"""
    result = ValidationResult(
        rule_name="test_rule",
        passed=True,
        message="Test passed",
        severity="info",
    )
    assert result.rule_name == "test_rule"
    assert result.passed is True
    assert result.severity == "info"


def test_custom_rule_severity():
    """Test custom rule with different severity levels"""
    warning_rule = create_custom_rule(
        name="warning_rule",
        description="A warning rule",
        validate_fn=lambda r: "This is a warning" if not r.get('ok') else None,
        severity="warning",
    )

    record_fail = {'ok': False}
    result = warning_rule.execute(record_fail)
    assert result.passed is False
    assert result.severity == "warning"


def test_rule_with_no_validate_fn():
    """Test rule creation with custom validate function"""
    def always_fail(record):
        return "Always fails"

    rule = Rule(
        name="always_fail",
        description="Always fails rule",
        validate_fn=always_fail,
    )

    result = rule.execute({})
    assert result.passed is False


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])