"""Tests for reporter module."""
import csv
import os
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
from reporter import export_to_csv, read_from_csv, filter_issues_by_type, filter_issues_by_score, get_summary_stats


def test_export_to_csv_creates_file():
    """Test that export_to_csv creates a CSV file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = os.path.join(tmpdir, 'issues.csv')
        records = [
            {'record_id': '<EXAMPLE_RECORD_001>', 'page': 12, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 45},
            {'record_id': '<EXAMPLE_RECORD_001>', 'page': 23, 'issue_type': '缺页', 'suggestion': '补充缺失页', 'quality_score': 30},
        ]
        export_to_csv(records, output_path)
        assert os.path.exists(output_path), "CSV file should be created"


def test_export_to_csv_fieldnames():
    """Test that CSV contains expected fieldnames."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = os.path.join(tmpdir, 'issues.csv')
        records = [
            {'record_id': '<EXAMPLE_RECORD_001>', 'page': 1, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 50},
        ]
        export_to_csv(records, output_path)
        with open(output_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == ['record_id', 'page', 'issue_type', 'suggestion', 'quality_score']


def test_export_to_csv_content():
    """Test that CSV contains correct data."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = os.path.join(tmpdir, 'issues.csv')
        records = [
            {'record_id': '<EXAMPLE_RECORD_001>', 'page': 12, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 45},
        ]
        export_to_csv(records, output_path)
        with open(output_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 1
            assert rows[0]['record_id'] == '<EXAMPLE_RECORD_001>'
            assert rows[0]['page'] == '12'
            assert rows[0]['issue_type'] == '模糊'


def test_read_from_csv():
    """Test reading QC records from CSV."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = os.path.join(tmpdir, 'issues.csv')
        records = [
            {'record_id': '<EXAMPLE_RECORD_001>', 'page': 12, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 45},
            {'record_id': '<EXAMPLE_RECORD_002>', 'page': 5, 'issue_type': '缺页', 'suggestion': '补充', 'quality_score': 30},
        ]
        export_to_csv(records, output_path)
        read_records = read_from_csv(output_path)
        assert len(read_records) == 2
        assert read_records[0]['record_id'] == '<EXAMPLE_RECORD_001>'
        assert read_records[0]['quality_score'] == 45


def test_filter_issues_by_type():
    """Test filtering records by issue type."""
    records = [
        {'record_id': 'R1', 'page': 1, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 45},
        {'record_id': 'R2', 'page': 2, 'issue_type': '缺页', 'suggestion': '补充', 'quality_score': 30},
        {'record_id': 'R3', 'page': 3, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 50},
    ]
    blurred = filter_issues_by_type(records, '模糊')
    assert len(blurred) == 2
    missing = filter_issues_by_type(records, '缺页')
    assert len(missing) == 1


def test_filter_issues_by_score():
    """Test filtering records by quality score range."""
    records = [
        {'record_id': 'R1', 'page': 1, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 45},
        {'record_id': 'R2', 'page': 2, 'issue_type': '缺页', 'suggestion': '补充', 'quality_score': 30},
        {'record_id': 'R3', 'page': 3, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 70},
    ]
    filtered = filter_issues_by_score(records, min_score=40, max_score=60)
    assert len(filtered) == 1
    assert filtered[0]['record_id'] == 'R1'


def test_get_summary_stats():
    """Test summary statistics calculation."""
    records = [
        {'record_id': 'R1', 'page': 1, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 45},
        {'record_id': 'R2', 'page': 2, 'issue_type': '缺页', 'suggestion': '补充', 'quality_score': 30},
        {'record_id': 'R3', 'page': 3, 'issue_type': '模糊', 'suggestion': '重新扫描', 'quality_score': 50},
    ]
    stats = get_summary_stats(records)
    assert stats['total_issues'] == 3
    assert stats['by_type']['模糊'] == 2
    assert stats['by_type']['缺页'] == 1
    assert stats['avg_score'] == (45 + 30 + 50) / 3


def test_get_summary_stats_empty():
    """Test summary stats with empty records."""
    stats = get_summary_stats([])
    assert stats['total_issues'] == 0
    assert stats['avg_score'] == 0.0