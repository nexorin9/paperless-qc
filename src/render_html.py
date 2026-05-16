"""HTML report rendering module."""
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from jinja2 import Environment, FileSystemLoader, Template


def render_html_report(
    issues: List[Dict[str, Any]],
    overall_score: float,
    record_id: str,
    output_path: str,
    template_path: Optional[str] = None
) -> str:
    """Render HTML quality control report from issues data.

    Args:
        issues: List of issue dictionaries with keys:
            - page: 页码
            - issue_type: 疑点类型
            - description: 描述
            - suggestion: 建议操作
        overall_score: Overall quality score (0-100)
        record_id: 病案号
        output_path: Output HTML file path
        template_path: Optional path to custom template directory

    Returns:
        Path to rendered HTML file
    """
    if template_path is None:
        template_dir = Path(__file__).parent / "templates"
        template_file = template_dir / "qc_report.html"
        if template_file.exists():
            env = Environment(loader=FileSystemLoader(str(template_dir)))
            template = env.get_template("qc_report.html")
        else:
            template_content = get_default_template()
            template = Environment().from_string(template_content)
    else:
        template_dir = Path(template_path)
        env = Environment(loader=FileSystemLoader(str(template_dir)))
        template = env.get_template("qc_report.html")

    stats = _compute_stats(issues)

    html_content = template.render(
        record_id=record_id,
        overall_score=overall_score,
        issues=issues,
        stats=stats,
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(html_content, encoding="utf-8")

    return str(output_file)


def _compute_stats(issues: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute statistics from issues list."""
    if not issues:
        return {
            "total": 0,
            "by_type": {},
            "pages_with_issues": []
        }

    by_type: Dict[str, int] = {}
    pages_with_issues: List[int] = []

    for issue in issues:
        issue_type = issue.get("issue_type", "未知")
        by_type[issue_type] = by_type.get(issue_type, 0) + 1

        page = issue.get("page")
        if page and page not in pages_with_issues:
            pages_with_issues.append(page)

    return {
        "total": len(issues),
        "by_type": by_type,
        "pages_with_issues": sorted(pages_with_issues)
    }


def get_default_template() -> str:
    """Return the default template content as a string for inline use."""
    return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>病历质检报告 - {{ record_id }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: #f5f5f5;
            padding: 20px;
            color: #333;
        }
        .container {
            max-width: 1100px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 12px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
            color: white;
            padding: 30px;
        }
        .header h1 {
            font-size: 24px;
            margin-bottom: 8px;
        }
        .header .meta {
            font-size: 14px;
            opacity: 0.9;
        }
        .score-section {
            display: flex;
            gap: 20px;
            padding: 25px 30px;
            border-bottom: 1px solid #f0f0f0;
        }
        .score-card {
            flex: 1;
            background: #fafafa;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
        }
        .score-value {
            font-size: 42px;
            font-weight: bold;
            color: #1890ff;
        }
        .score-value.good { color: #52c41a; }
        .score-value.warning { color: #faad14; }
        .score-value.bad { color: #f5222d; }
        .score-label {
            font-size: 14px;
            color: #666;
            margin-top: 4px;
        }
        .stats-row {
            display: flex;
            gap: 15px;
            margin-top: 15px;
        }
        .stat-item {
            flex: 1;
            background: #e6f7ff;
            border-radius: 6px;
            padding: 12px;
            text-align: center;
        }
        .stat-value {
            font-size: 22px;
            font-weight: bold;
            color: #1890ff;
        }
        .stat-label {
            font-size: 12px;
            color: #666;
        }
        .content {
            padding: 25px 30px;
        }
        .section-title {
            font-size: 16px;
            font-weight: 600;
            color: #333;
            margin-bottom: 15px;
            padding-left: 10px;
            border-left: 3px solid #1890ff;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }
        th, td {
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #f0f0f0;
        }
        th {
            background: #fafafa;
            font-weight: 600;
            color: #333;
            font-size: 14px;
        }
        td {
            font-size: 14px;
            color: #555;
        }
        tr:hover {
            background: #f5f5f5;
        }
        .issue-type {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 500;
        }
        .issue-type.missing { background: #fff1f0; color: #cf1322; }
        .issue-type.blur { background: #fff7e6; color: #d46b08; }
        .issue-type.missing-field { background: #f9f0ff; color: #722ed1; }
        .issue-type.default { background: #f0f0f0; color: #666; }
        .page-chart {
            background: #fafafa;
            border-radius: 8px;
            padding: 20px;
            margin-top: 15px;
        }
        .page-bars {
            display: flex;
            flex-wrap: wrap;
            gap: 4px;
            margin-top: 10px;
        }
        .page-bar {
            width: 28px;
            height: 28px;
            border-radius: 4px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 10px;
            font-weight: 500;
            background: #e6f7ff;
            color: #1890ff;
        }
        .page-bar.has-issue {
            background: #fff1f0;
            color: #cf1322;
        }
        .footer {
            padding: 15px 30px;
            background: #fafafa;
            font-size: 12px;
            color: #999;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>病历质检报告</h1>
            <div class="meta">病案号：{{ record_id }} &nbsp;|&nbsp; 生成时间：{{ generated_at }}</div>
        </div>

        <div class="score-section">
            <div class="score-card">
                <div class="score-value {% if overall_score >= 80 %}good{% elif overall_score >= 60 %}warning{% else %}bad{% endif %}">
                    {{ "%.0f"|format(overall_score) }}
                </div>
                <div class="score-label">综合质量评分</div>
                <div class="stats-row">
                    <div class="stat-item">
                        <div class="stat-value">{{ stats.total }}</div>
                        <div class="stat-label">疑点总数</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{{ stats.pages_with_issues|length }}</div>
                        <div class="stat-label">涉及页数</div>
                    </div>
                </div>
            </div>
            <div class="score-card">
                <div class="score-value">{{ (overall_score / 20)|round(1) }}</div>
                <div class="score-label">星级评分</div>
                <div class="stats-row">
                    {% for issue_type, count in stats.by_type.items() %}
                    <div class="stat-item">
                        <div class="stat-value">{{ count }}</div>
                        <div class="stat-label">{{ issue_type }}</div>
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>

        <div class="content">
            <div class="section-title">疑点详情</div>
            {% if issues %}
            <table>
                <thead>
                    <tr>
                        <th>页码</th>
                        <th>类型</th>
                        <th>描述</th>
                        <th>建议操作</th>
                    </tr>
                </thead>
                <tbody>
                    {% for issue in issues %}
                    <tr>
                        <td>{{ issue.page }}</td>
                        <td><span class="issue-type {% if issue.issue_type == '缺页' %}missing{% elif issue.issue_type == '模糊' %}blur{% elif issue.issue_type == '字段缺失' %}missing-field{% else %}default{% endif %}">{{ issue.issue_type }}</span></td>
                        <td>{{ issue.description }}</td>
                        <td>{{ issue.suggestion }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% else %}
            <p style="color:#52c41a;font-size:14px;padding:20px;text-align:center;">未发现异常，质检通过</p>
            {% endif %}

            <div class="section-title" style="margin-top:30px;">页码分布</div>
            <div class="page-chart">
                <div class="page-bars">
                    {% for page in stats.pages_with_issues %}
                    <div class="page-bar has-issue">{{ page }}</div>
                    {% endfor %}
                </div>
                <p style="font-size:12px;color:#999;margin-top:10px;">
                    共 {{ stats.pages_with_issues|length }} 页存在问题
                </p>
            </div>
        </div>

        <div class="footer">
            由 Paperless-QC 病历质量控制系统生成 &nbsp;|&nbsp; 仅供内部质控使用
        </div>
    </div>
</body>
</html>"""


def create_default_template(template_dir: Path) -> None:
    """Create the default HTML template file.

    Args:
        template_dir: Directory to create template in
    """
    template_dir.mkdir(parents=True, exist_ok=True)
    template_file = template_dir / "qc_report.html"
    template_file.write_text(get_default_template(), encoding="utf-8")