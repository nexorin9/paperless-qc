"""Report generation module for quality control results."""
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional


def export_to_csv(records: List[Dict[str, Any]], output_path: str) -> None:
    """Export quality control records to CSV file.

    Args:
        records: List of QC record dictionaries with keys:
            - record_id: 病案号
            - page: 页码
            - issue_type: 疑点类型 (缺页/模糊/字段缺失)
            - suggestion: 建议操作
            - quality_score: 质量评分 (0-100)
        output_path: Output CSV file path
    """
    fieldnames = ['record_id', 'page', 'issue_type', 'suggestion', 'quality_score']

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            row = {
                'record_id': record.get('record_id', ''),
                'page': record.get('page', ''),
                'issue_type': record.get('issue_type', ''),
                'suggestion': record.get('suggestion', ''),
                'quality_score': record.get('quality_score', '')
            }
            writer.writerow(row)


def read_from_csv(csv_path: str) -> List[Dict[str, Any]]:
    """Read QC records from CSV file.

    Args:
        csv_path: Input CSV file path

    Returns:
        List of QC record dictionaries
    """
    records = []
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append({
                'record_id': row.get('record_id', ''),
                'page': row.get('page', ''),
                'issue_type': row.get('issue_type', ''),
                'suggestion': row.get('suggestion', ''),
                'quality_score': int(row['quality_score']) if row.get('quality_score', '').isdigit() else None
            })
    return records


def filter_issues_by_type(records: List[Dict[str, Any]], issue_type: str) -> List[Dict[str, Any]]:
    """Filter records by issue type.

    Args:
        records: List of QC records
        issue_type: Issue type to filter (缺页/模糊/字段缺失)

    Returns:
        Filtered records
    """
    return [r for r in records if r.get('issue_type') == issue_type]


def filter_issues_by_score(records: List[Dict[str, Any]], min_score: int = 0, max_score: int = 100) -> List[Dict[str, Any]]:
    """Filter records by quality score range.

    Args:
        records: List of QC records
        min_score: Minimum quality score (inclusive)
        max_score: Maximum quality score (inclusive)

    Returns:
        Filtered records
    """
    return [
        r for r in records
        if r.get('quality_score') is not None
        and min_score <= r['quality_score'] <= max_score
    ]


def get_summary_stats(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Get summary statistics from QC records.

    Args:
        records: List of QC records

    Returns:
        Summary statistics dictionary
    """
    if not records:
        return {
            'total_issues': 0,
            'by_type': {},
            'avg_score': 0.0
        }

    by_type = {}
    total_score = 0
    scored_count = 0

    for record in records:
        issue_type = record.get('issue_type', '未知')
        by_type[issue_type] = by_type.get(issue_type, 0) + 1

        score = record.get('quality_score')
        if score is not None:
            total_score += score
            scored_count += 1

    return {
        'total_issues': len(records),
        'by_type': by_type,
        'avg_score': total_score / scored_count if scored_count > 0 else 0.0
    }