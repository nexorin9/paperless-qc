"""Tests for HTML report rendering module."""
import pytest
from pathlib import Path
import tempfile
import shutil

from src.render_html import (
    render_html_report,
    get_default_template,
    _compute_stats,
    create_default_template,
)


class TestRenderHtmlReport:
    """Test render_html_report function."""

    def test_render_with_issues(self):
        """Test HTML rendering with sample issues."""
        issues = [
            {
                "page": 12,
                "issue_type": "模糊",
                "description": "图像质量低下，文字模糊",
                "suggestion": "重新扫描或拍摄",
            },
            {
                "page": 15,
                "issue_type": "缺页",
                "description": "第13-14页缺失",
                "suggestion": "补充缺失页面",
            },
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = str(Path(tmpdir) / "report.html")
            result = render_html_report(issues, 72.5, "E20240001", output_path)
            assert Path(result).exists()
            content = Path(result).read_text(encoding="utf-8")
            assert "E20240001" in content
            assert "72" in content
            assert "模糊" in content
            assert "缺页" in content

    def test_render_empty_issues(self):
        """Test HTML rendering with no issues."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = str(Path(tmpdir) / "report.html")
            result = render_html_report([], 95.0, "E20240002", output_path)
            content = Path(result).read_text(encoding="utf-8")
            assert "95" in content
            assert "未发现异常" in content

    def test_render_custom_template(self):
        """Test HTML rendering with custom template directory."""
        issues = [{"page": 1, "issue_type": "字段缺失", "description": "缺入院日期", "suggestion": "补充"}]
        with tempfile.TemporaryDirectory() as tmpdir:
            custom_template_dir = Path(tmpdir) / "custom_templates"
            custom_template_dir.mkdir()
            template_content = "<html><body><h1>Custom: {{ record_id }}</h1></body></html>"
            (custom_template_dir / "qc_report.html").write_text(template_content, encoding="utf-8")
            output_path = str(Path(tmpdir) / "report.html")
            result = render_html_report([], 80.0, "E20240003", output_path, str(custom_template_dir))
            content = Path(result).read_text(encoding="utf-8")
            assert "Custom: E20240003" in content


class TestComputeStats:
    """Test _compute_stats helper function."""

    def test_compute_stats_with_issues(self):
        """Test stats computation with mixed issue types."""
        issues = [
            {"page": 1, "issue_type": "模糊"},
            {"page": 2, "issue_type": "模糊"},
            {"page": 5, "issue_type": "缺页"},
        ]
        stats = _compute_stats(issues)
        assert stats["total"] == 3
        assert stats["by_type"]["模糊"] == 2
        assert stats["by_type"]["缺页"] == 1
        assert stats["pages_with_issues"] == [1, 2, 5]

    def test_compute_stats_empty(self):
        """Test stats computation with empty list."""
        stats = _compute_stats([])
        assert stats["total"] == 0
        assert stats["by_type"] == {}
        assert stats["pages_with_issues"] == []

    def test_compute_stats_unique_pages(self):
        """Test that duplicate page numbers are deduplicated."""
        issues = [
            {"page": 1, "issue_type": "模糊"},
            {"page": 1, "issue_type": "缺页"},
            {"page": 2, "issue_type": "字段缺失"},
        ]
        stats = _compute_stats(issues)
        assert len(stats["pages_with_issues"]) == 2


class TestGetDefaultTemplate:
    """Test get_default_template function."""

    def test_returns_string(self):
        """Test that default template is returned as string."""
        result = get_default_template()
        assert isinstance(result, str)
        assert len(result) > 100

    def test_contains_required_elements(self):
        """Test that default template contains essential HTML structure."""
        result = get_default_template()
        assert "<!DOCTYPE html>" in result
        assert "lang=" in result


class TestCreateDefaultTemplate:
    """Test create_default_template function."""

    def test_creates_template_file(self):
        """Test that template file is created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            template_dir = Path(tmpdir) / "templates"
            create_default_template(template_dir)
            template_file = template_dir / "qc_report.html"
            assert template_file.exists()
            content = template_file.read_text(encoding="utf-8")
            assert "<!DOCTYPE html>" in content

    def test_creates_parent_dir(self):
        """Test that parent directories are created if missing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            template_dir = Path(tmpdir) / "deep" / "nested" / "templates"
            create_default_template(template_dir)
            assert (template_dir / "qc_report.html").exists()