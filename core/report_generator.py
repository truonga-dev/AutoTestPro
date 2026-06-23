# core/report_generator.py
"""
Module tạo báo cáo kiểm thử
============================
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

import pandas as pd
from jinja2 import Template
from loguru import logger


class ReportGenerator:
    """
    Tạo báo cáo kiểm thử
    
    Output formats:
    - HTML (đẹp, dễ đọc)
    - JSON (cho automation)
    - Excel (cho phân tích)
    """
    
    def __init__(self, output_dir: str = "reports"):
        """
        Khởi tạo Report Generator
        
        Args:
            output_dir: Thư mục output
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"📊 Report Generator ready (output: {output_dir})")
    
    def generate_html_report(
        self,
        test_results: List[Dict],
        title: str = "Test Report",
        include_summary: bool = True
    ) -> str:
        """
        Tạo báo cáo HTML
        
        Args:
            test_results: Kết quả test
            title: Tiêu đề báo cáo
            include_summary: Có thêm phần tổng quan không
            
        Returns:
            str: Đường dẫn file HTML
        """
        html_template = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .header p { font-size: 1.1em; opacity: 0.9; }
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
        }
        .summary-card {
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            color: white;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        .summary-card.pass { background: linear-gradient(135deg, #11998e, #38ef7d); }
        .summary-card.fail { background: linear-gradient(135deg, #eb3349, #f45c43); }
        .summary-card.total { background: linear-gradient(135deg, #4facfe, #00f2fe); }
        .summary-card h3 { font-size: 1em; margin-bottom: 10px; opacity: 0.9; }
        .summary-card .number { font-size: 2.5em; font-weight: bold; }
        .content { padding: 30px; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th {
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }
        td { padding: 12px 15px; border-bottom: 1px solid #eee; }
        tr:hover { background: #f8f9fa; }
        .status-pass { 
            background: #d4edda; 
            color: #155724; 
            padding: 5px 10px; 
            border-radius: 5px;
            font-weight: bold;
        }
        .status-fail { 
            background: #f8d7da; 
            color: #721c24; 
            padding: 5px 10px; 
            border-radius: 5px;
            font-weight: bold;
        }
        .footer {
            text-align: center;
            padding: 20px;
            color: #666;
            border-top: 1px solid #eee;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 {{ title }}</h1>
            <p>Generated: {{ generation_time }}</p>
            <p>AutoTestPro v2.0.0</p>
        </div>
        
        {% if include_summary %}
        <div class="summary">
            <div class="summary-card total">
                <h3>Total Tests</h3>
                <div class="number">{{ total_tests }}</div>
            </div>
            <div class="summary-card pass">
                <h3>Passed</h3>
                <div class="number">{{ passed_tests }}</div>
            </div>
            <div class="summary-card fail">
                <h3>Failed</h3>
                <div class="number">{{ failed_tests }}</div>
            </div>
        </div>
        {% endif %}
        
        <div class="content">
            <h2>📋 Test Results</h2>
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Test Name</th>
                        <th>Category</th>
                        <th>Status</th>
                        <th>Details</th>
                    </tr>
                </thead>
                <tbody>
                    {% for result in results %}
                    <tr>
                        <td>{{ loop.index }}</td>
                        <td>{{ result.test_name }}</td>
                        <td>{{ result.category }}</td>
                        <td>
                            <span class="{% if result.passed %}status-pass{% else %}status-fail{% endif %}">
                                {{ "✅ PASS" if result.passed else "❌ FAIL" }}
                            </span>
                        </td>
                        <td>{{ result.details }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>AutoTestPro - Automated Testing Tool | Generated at {{ generation_time }}</p>
        </div>
    </div>
</body>
</html>
        """
        
        template = Template(html_template)
        
        # Calculate summary
        total_tests = len(test_results)
        passed_tests = sum(1 for r in test_results if r.get('passed', False))
        failed_tests = total_tests - passed_tests
        
        html_content = template.render(
            title=title,
            generation_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_tests=total_tests,
            passed_tests=passed_tests,
            failed_tests=failed_tests,
            include_summary=include_summary,
            results=test_results
        )
        
        # Save to file
        filename = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"✅ HTML report saved: {filepath}")
        return str(filepath)
    
    def generate_json_report(self, test_results: List[Dict], filename: str = None) -> str:
        """
        Tạo báo cáo JSON
        
        Args:
            test_results: Kết quả test
            filename: Tên file (optional)
            
        Returns:
            str: Đường dẫn file JSON
        """
        if not filename:
            filename = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.output_dir / filename
        
        report = {
            "generated_at": datetime.now().isoformat(),
            "tool": "AutoTestPro v2.0.0",
            "total_tests": len(test_results),
            "passed_tests": sum(1 for r in test_results if r.get('passed', False)),
            "failed_tests": sum(1 for r in test_results if not r.get('passed', False)),
            "results": test_results
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ JSON report saved: {filepath}")
        return str(filepath)
    
    def generate_excel_report(self, test_results: List[Dict], filename: str = None) -> str:
        """
        Tạo báo cáo Excel
        
        Args:
            test_results: Kết quả test
            filename: Tên file (optional)
            
        Returns:
            str: Đường dẫn file Excel
        """
        if not filename:
            filename = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = self.output_dir / filename
        
        # Convert to DataFrame
        df = pd.DataFrame(test_results)
        
        # Save to Excel với formatting
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Test Results', index=False)
            
            # Lấy worksheet để format
            worksheet = writer.sheets['Test Results']
            
            # Set column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        logger.info(f"✅ Excel report saved: {filepath}")
        return str(filepath)