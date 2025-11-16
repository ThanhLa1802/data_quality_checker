import pandas as pd
import json
from jinja2 import Template

HTML_TEMPLATE = """
<html>
<head>
    <title>Data Quality Report</title>
</head>
<body>
    <h1>Data Quality Report</h1>
    <p>Total rows: {{ total_rows }}</p>
    <p>Rows with issues: {{ total_issues }}</p>
    <p>Quality Score: {{ quality_score }}</p>

    <h2>Anomalies ({{ anomalies|length }})</h2>
    <ul>
    {% for idx in anomalies %}
        <li>Row {{ idx }}</li>
    {% endfor %}
    </ul>

    <h2>Invalid Values</h2>
    <ul>
    {% for col, rows in invalid_values.items() %}
        <li>{{ col }}: Rows {{ rows }}</li>
    {% endfor %}
    </ul>

    <h2>Missing Values</h2>
    <ul>
    {% for col, count in missing_values.items() %}
        <li>{{ col }}: {{ count }}</li>
    {% endfor %}
    </ul>
</body>
</html>
"""

def generate_html_report(report: dict, output_file: str):
    template = Template(HTML_TEMPLATE)
    html_content = template.render(
        total_rows=report.get('total_rows', 0),
        total_issues=report.get('total_rows_with_issues', 0),
        quality_score=report.get('quality_score', 0),
        anomalies=report.get('anomalies', []),
        invalid_values=report.get('invalid_values', {}),
        missing_values=report.get('missing_values', {})
    )
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
