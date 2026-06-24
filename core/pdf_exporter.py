# core/pdf_exporter.py
"""
PDF Report Exporter
Xuất báo cáo chuyên nghiệp dạng PDF
"""

from datetime import datetime
from pathlib import Path
from loguru import logger
import json


class PDFExporter:
    """Xuất báo cáo PDF chuyên nghiệp"""
    
    def __init__(self):
        self.template = self._get_html_template()
    
    def _get_html_template(self):
        """HTML template cho báo cáo PDF"""
        return """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>{{ title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Arial, sans-serif;
            color: #1a1a2e;
            padding: 40px;
            max-width: 800px;
            margin: 0 auto;
        }
        .header {
            background: linear-gradient(135deg, #6366F1, #06B6D4);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            text-align: center;
        }
        .header h1 { font-size: 28px; margin-bottom: 5px; }
        .header p { font-size: 14px; opacity: 0.9; }
        .summary {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin-bottom: 30px;
        }
        .summary-card {
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            color: white;
        }
        .summary-card.success { background: #10B981; }
        .summary-card.warning { background: #F59E0B; }
        .summary-card.error { background: #EF4444; }
        .summary-card.info { background: #3B82F6; }
        .summary-card .number { font-size: 36px; font-weight: bold; }
        .summary-card .label { font-size: 12px; text-transform: uppercase; opacity: 0.9; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
        }
        th {
            background: #6366F1;
            color: white;
            padding: 12px;
            text-align: left;
            font-size: 12px;
            text-transform: uppercase;
        }
        td {
            padding: 10px 12px;
            border-bottom: 1px solid #e5e7eb;
            font-size: 13px;
        }
        tr:hover { background: #f9fafb; }
        .badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: bold;
            color: white;
        }
        .badge.critical { background: #EF4444; }
        .badge.high { background: #F97316; }
        .badge.medium { background: #F59E0B; }
        .badge.low { background: #10B981; }
        .section {
            margin-bottom: 30px;
        }
        .section h2 {
            font-size: 18px;
            color: #6366F1;
            margin-bottom: 15px;
            border-bottom: 2px solid #6366F1;
            padding-bottom: 8px;
        }
        .footer {
            text-align: center;
            color: #9ca3af;
            font-size: 11px;
            margin-top: 40px;
            border-top: 1px solid #e5e7eb;
            padding-top: 20px;
        }
        .recommendation {
            background: #fef3c7;
            border-left: 4px solid #F59E0B;
            padding: 12px 16px;
            margin: 8px 0;
            border-radius: 4px;
        }
        .score-circle {
            width: 100px;
            height: 100px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 20px auto;
            font-size: 32px;
            font-weight: bold;
            color: white;
        }
        @media print {
            body { padding: 20px; }
            .header { break-inside: avoid; }
            table { break-inside: avoid; }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 {{ title }}</h1>
        <p>Generated: {{ date }} | AutoTestPro v3.0</p>
    </div>
    
    <div class="summary">
        <div class="summary-card success">
            <div class="number">{{ passed }}</div>
            <div class="label">Passed</div>
        </div>
        <div class="summary-card error">
            <div class="number">{{ failed }}</div>
            <div class="label">Failed</div>
        </div>
        <div class="summary-card warning">
            <div class="number">{{ warnings }}</div>
            <div class="label">Warnings</div>
        </div>
    </div>
    
    <div class="section">
        <h2>📊 Test Results</h2>
        <table>
            <thead>
                <tr>
                    <th>Test</th>
                    <th>Status</th>
                    <th>Category</th>
                    <th>Details</th>
                </tr>
            </thead>
            <tbody>
                {{ table_rows }}
            </tbody>
        </table>
    </div>
    
    <div class="section">
        <h2>🛡️ Security Score</h2>
        <div class="score-circle" style="background: {{ score_color }};">
            {{ security_score }}%
        </div>
        <p style="text-align: center; color: #6b7280;">Overall Security Rating</p>
    </div>
    
    <div class="section">
        <h2>📋 Recommendations</h2>
        {{ recommendations }}
    </div>
    
    <div class="footer">
        <p>AutoTestPro v3.0 - Professional Automated Testing Suite</p>
        <p>© 2024 AutoTestPro Team | MIT License</p>
    </div>
</body>
</html>
"""
    
    def generate_html_report(self, title, data, output_path=None):
        """Tạo báo cáo HTML"""
        from jinja2 import Template
        
        template = Template(self.template)
        
        # Chuẩn bị dữ liệu
        passed = data.get('passed', 0)
        failed = data.get('failed', 0)
        warnings = data.get('warnings', 0)
        score = data.get('security_score', 0)
        
        # Table rows
        table_rows = ""
        for result in data.get('results', []):
            status_class = 'success' if result.get('passed') else 'error'
            table_rows += f"""
                <tr>
                    <td>{result.get('test', '')}</td>
                    <td><span class="badge {'success' if result.get('passed') else 'error'}">{'✅ PASS' if result.get('passed') else '❌ FAIL'}</span></td>
                    <td>{result.get('category', '')}</td>
                    <td>{result.get('details', '')}</td>
                </tr>
            """
        
        # Recommendations
        recommendations = ""
        for rec in data.get('recommendations', []):
            recommendations += f'<div class="recommendation">🔧 {rec}</div>'
        
        # Score color
        if score >= 80:
            score_color = "#10B981"
        elif score >= 50:
            score_color = "#F59E0B"
        else:
            score_color = "#EF4444"
        
        html_content = template.render(
            title=title,
            date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            passed=passed,
            failed=failed,
            warnings=warnings,
            table_rows=table_rows,
            security_score=score,
            score_color=score_color,
            recommendations=recommendations or '<p style="color: #9ca3af;">No recommendations</p>'
        )
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"✅ HTML report saved: {output_path}")
        
        return html_content
    
    def export_to_pdf(self, html_content, output_path):
        """Chuyển HTML thành PDF (cần wkhtmltopdf hoặc weasyprint)"""
        try:
            # Thử dùng weasyprint
            from weasyprint import HTML
            HTML(string=html_content).write_pdf(output_path)
            logger.info(f"✅ PDF exported: {output_path}")
            return output_path
        except ImportError:
            pass
        
        try:
            # Thử dùng pdfkit (wkhtmltopdf)
            import pdfkit
            pdfkit.from_string(html_content, output_path)
            logger.info(f"✅ PDF exported: {output_path}")
            return output_path
        except ImportError:
            pass
        
        # Fallback: Lưu HTML
        html_path = output_path.replace('.pdf', '.html')
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        logger.warning(f"⚠️ Cannot export PDF. HTML saved: {html_path}")
        return html_path
    
    def generate_comprehensive_report(self, data, output_dir="reports"):
        """Tạo báo cáo tổng hợp"""
        Path(output_dir).mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # HTML Report
        html_path = Path(output_dir) / f"report_{timestamp}.html"
        self.generate_html_report(
            "AutoTestPro Test Report",
            data,
            str(html_path)
        )
        
        # JSON Report
        json_path = Path(output_dir) / f"report_{timestamp}.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        
        # Try PDF
        pdf_path = Path(output_dir) / f"report_{timestamp}.pdf"
        try:
            self.export_to_pdf(
                self.generate_html_report("AutoTestPro Test Report", data),
                str(pdf_path)
            )
        except:
            pass
        
        return {
            'html': str(html_path),
            'json': str(json_path),
            'pdf': str(pdf_path) if pdf_path.exists() else None
        }