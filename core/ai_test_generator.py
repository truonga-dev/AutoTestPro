# core/ai_test_generator.py
"""
AI-Powered Test Case Generator
Tự động sinh test cases từ nội dung website
"""

import json
import re
from datetime import datetime
from pathlib import Path
from loguru import logger
from bs4 import BeautifulSoup


class AITestGenerator:
    """AI Test Generator - Phân tích website và tự động sinh test cases"""
    
    def __init__(self, driver=None):
        self.driver = driver
        self.test_cases = []
    
    def analyze_page(self, url, html_content=None):
        """Phân tích trang web để sinh test cases"""
        logger.info(f"🤖 Analyzing page: {url}")
        
        if html_content is None and self.driver:
            html_content = self.driver.page_source
        
        if not html_content:
            return {"error": "No HTML content available"}
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        analysis = {
            "url": url,
            "title": soup.title.string if soup.title else "",
            "elements": {},
            "forms": [],
            "links": [],
            "interactive_elements": []
        }
        
        # Phân tích forms
        forms = soup.find_all('form')
        for i, form in enumerate(forms):
            form_info = {
                "id": form.get('id', f'form_{i}'),
                "action": form.get('action', ''),
                "method": form.get('method', 'get').upper(),
                "inputs": []
            }
            
            for input_field in form.find_all(['input', 'textarea', 'select']):
                input_info = {
                    "type": input_field.get('type', 'text'),
                    "name": input_field.get('name', ''),
                    "id": input_field.get('id', ''),
                    "required": input_field.get('required') is not None,
                    "placeholder": input_field.get('placeholder', '')
                }
                form_info["inputs"].append(input_info)
            
            analysis["forms"].append(form_info)
        
        # Phân tích links
        links = soup.find_all('a', href=True)
        for link in links[:20]:
            analysis["links"].append({
                "text": link.get_text(strip=True)[:50],
                "href": link['href'],
                "is_external": link['href'].startswith(('http://', 'https://')),
                "is_anchor": link['href'].startswith('#')
            })
        
        # Phân tích buttons
        buttons = soup.find_all('button')
        for btn in buttons:
            analysis["interactive_elements"].append({
                "type": "button",
                "text": btn.get_text(strip=True)[:30],
                "id": btn.get('id', ''),
                "class": btn.get('class', [])
            })
        
        # Phân tích inputs ngoài form
        standalone_inputs = soup.find_all('input')
        for inp in standalone_inputs[:10]:
            if not inp.find_parent('form'):
                analysis["interactive_elements"].append({
                    "type": "input",
                    "input_type": inp.get('type', 'text'),
                    "name": inp.get('name', ''),
                    "id": inp.get('id', ''),
                    "placeholder": inp.get('placeholder', '')
                })
        
        # Đếm elements
        for tag in ['h1', 'h2', 'h3', 'img', 'video', 'iframe', 'nav', 'footer', 'header']:
            count = len(soup.find_all(tag))
            if count > 0:
                analysis["elements"][tag] = count
        
        return analysis
    
    def generate_test_cases(self, url, analysis):
        """Sinh test cases từ phân tích"""
        logger.info(f"📝 Generating test cases for: {url}")
        
        test_cases = []
        tc_id = 1
        
        # 1. Test case: Trang tải thành công
        test_cases.append({
            "test_id": f"AI_{tc_id:03d}",
            "test_name": "Page Load Verification",
            "category": "Functional",
            "priority": "HIGH",
            "steps": [
                {"action": "navigate", "url": url},
                {"action": "verify_title", "expected": analysis.get("title", "")},
                {"action": "wait", "seconds": 2}
            ]
        })
        tc_id += 1
        
        # 2. Test case: Kiểm tra navigation (nếu có)
        if analysis["elements"].get("nav", 0) > 0:
            test_cases.append({
                "test_id": f"AI_{tc_id:03d}",
                "test_name": "Navigation Bar Verification",
                "category": "UI",
                "priority": "HIGH",
                "steps": [
                    {"action": "navigate", "url": url},
                    {"action": "verify_element", "by": "TAG_NAME", "value": "nav"},
                    {"action": "check_links"}
                ]
            })
            tc_id += 1
        
        # 3. Test cases cho mỗi form
        for form in analysis["forms"]:
            test_cases.append({
                "test_id": f"AI_{tc_id:03d}",
                "test_name": f"Form Validation: {form['id']}",
                "category": "Functional",
                "priority": "HIGH",
                "steps": self._generate_form_test_steps(url, form)
            })
            tc_id += 1
            
            # Test case: Submit form trống
            if form["method"] == "POST":
                test_cases.append({
                    "test_id": f"AI_{tc_id:03d}",
                    "test_name": f"Empty Form Submit: {form['id']}",
                    "category": "Validation",
                    "priority": "MEDIUM",
                    "steps": self._generate_empty_form_steps(url, form)
                })
                tc_id += 1
        
        # 4. Test case: Responsive design
        test_cases.append({
            "test_id": f"AI_{tc_id:03d}",
            "test_name": "Responsive Design Check",
            "category": "UI/UX",
            "priority": "MEDIUM",
            "steps": [
                {"action": "navigate", "url": url},
                {"action": "check_responsive"}
            ]
        })
        tc_id += 1
        
        # 5. Test case: Hình ảnh
        if analysis["elements"].get("img", 0) > 0:
            test_cases.append({
                "test_id": f"AI_{tc_id:03d}",
                "test_name": "Image Alt Text Verification",
                "category": "Accessibility",
                "priority": "MEDIUM",
                "steps": [
                    {"action": "navigate", "url": url},
                    {"action": "check_images"}
                ]
            })
            tc_id += 1
        
        # 6. Test case: Links
        if analysis["links"]:
            test_cases.append({
                "test_id": f"AI_{tc_id:03d}",
                "test_name": "Broken Links Check",
                "category": "Functional",
                "priority": "HIGH",
                "steps": [
                    {"action": "navigate", "url": url},
                    {"action": "check_links"}
                ]
            })
            tc_id += 1
        
        # 7. Test case: SEO
        test_cases.append({
            "test_id": f"AI_{tc_id:03d}",
            "test_name": "SEO Basic Check",
            "category": "SEO",
            "priority": "MEDIUM",
            "steps": [
                {"action": "navigate", "url": url},
                {"action": "verify_element", "by": "CSS_SELECTOR", "value": "meta[name='description']"},
                {"action": "verify_title", "expected": ""}
            ]
        })
        
        return test_cases
    
    def _generate_form_test_steps(self, url, form):
        """Sinh steps test cho form"""
        steps = [{"action": "navigate", "url": url}]
        
        for inp in form["inputs"]:
            if inp["type"] in ["text", "email", "password", "tel", "number"]:
                test_value = self._get_test_value(inp)
                steps.append({
                    "action": "input",
                    "by": "NAME" if inp["name"] else "ID",
                    "value": inp["name"] or inp["id"],
                    "text": test_value
                })
        
        # Click submit nếu có button
        steps.append({
            "action": "click",
            "by": "CSS_SELECTOR",
            "value": f"form#{form['id']} button[type='submit'], form#{form['id']} input[type='submit']"
        })
        steps.append({"action": "wait", "seconds": 2})
        
        return steps
    
    def _generate_empty_form_steps(self, url, form):
        """Sinh steps test submit form trống"""
        steps = [{"action": "navigate", "url": url}]
        
        # Click submit không điền gì
        steps.append({
            "action": "click",
            "by": "CSS_SELECTOR",
            "value": f"form#{form['id']} button[type='submit']"
        })
        steps.append({"action": "wait", "seconds": 2})
        steps.append({"action": "verify_element", "by": "CLASS_NAME", "value": "error"})
        
        return steps
    
    def _get_test_value(self, input_info):
        """Lấy giá trị test phù hợp với loại input"""
        input_type = input_info.get("type", "text")
        name = input_info.get("name", "").lower()
        placeholder = input_info.get("placeholder", "").lower()
        
        # Dựa vào tên/placeholder để sinh giá trị phù hợp
        if "email" in name or "email" in placeholder or input_type == "email":
            return "test@example.com"
        elif "password" in name or input_type == "password":
            return "TestPass123!"
        elif "phone" in name or "tel" in name or input_type == "tel":
            return "+84123456789"
        elif "name" in name:
            return "Nguyen Van A"
        elif "age" in name or input_type == "number":
            return "25"
        elif "url" in name or input_type == "url":
            return "https://example.com"
        elif "date" in name or input_type == "date":
            return datetime.now().strftime("%Y-%m-%d")
        elif "search" in name or "search" in placeholder:
            return "test search query"
        else:
            return "Test Input Value"
    
    def generate_full_test_suite(self, url):
        """Sinh toàn bộ test suite từ URL"""
        logger.info(f"🤖 Generating full test suite for: {url}")
        
        # Lấy HTML content
        if self.driver:
            self.driver.get(url)
            import time
            time.sleep(2)
            html = self.driver.page_source
        else:
            import requests
            response = requests.get(url, timeout=10)
            html = response.text
        
        # Phân tích
        analysis = self.analyze_page(url, html)
        
        # Sinh test cases
        test_cases = self.generate_test_cases(url, analysis)
        
        # Tạo test suite
        test_suite = {
            "generated_by": "AI Test Generator",
            "generated_at": datetime.now().isoformat(),
            "url": url,
            "analysis_summary": {
                "title": analysis.get("title", ""),
                "forms_count": len(analysis.get("forms", [])),
                "links_count": len(analysis.get("links", [])),
                "elements": analysis.get("elements", {})
            },
            "total_test_cases": len(test_cases),
            "test_cases": test_cases
        }
        
        return test_suite
    
    def save_test_suite(self, test_suite, output_dir="tests"):
        """Lưu test suite ra file JSON"""
        Path(output_dir).mkdir(exist_ok=True)
        
        filename = f"ai_generated_tests_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = Path(output_dir) / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(test_suite, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📁 Test suite saved: {filepath}")
        return str(filepath)
    
    def generate_edge_cases(self, analysis):
        """Sinh edge cases (boundary testing)"""
        edge_cases = []
        tc_id = 100
        
        # SQL Injection test
        if analysis.get("forms"):
            edge_cases.append({
                "test_id": f"EDGE_{tc_id:03d}",
                "test_name": "SQL Injection Test",
                "category": "Security",
                "priority": "CRITICAL",
                "steps": [
                    {"action": "input", "by": "NAME", "value": analysis["forms"][0]["inputs"][0]["name"] if analysis["forms"][0]["inputs"] else "q", "text": "' OR '1'='1"}
                ]
            })
            tc_id += 1
        
        # XSS test
        if analysis.get("forms"):
            edge_cases.append({
                "test_id": f"EDGE_{tc_id:03d}",
                "test_name": "XSS Injection Test",
                "category": "Security",
                "priority": "CRITICAL",
                "steps": [
                    {"action": "input", "by": "NAME", "value": analysis["forms"][0]["inputs"][0]["name"] if analysis["forms"][0]["inputs"] else "q", "text": "<script>alert('XSS')</script>"}
                ]
            })
            tc_id += 1
        
        # Long input test
        if analysis.get("forms"):
            edge_cases.append({
                "test_id": f"EDGE_{tc_id:03d}",
                "test_name": "Maximum Length Input Test",
                "category": "Validation",
                "priority": "LOW",
                "steps": [
                    {"action": "input", "by": "NAME", "value": analysis["forms"][0]["inputs"][0]["name"] if analysis["forms"][0]["inputs"] else "q", "text": "A" * 10000}
                ]
            })
            tc_id += 1
        
        # Special characters test
        if analysis.get("forms"):
            edge_cases.append({
                "test_id": f"EDGE_{tc_id:03d}",
                "test_name": "Special Characters Input Test",
                "category": "Validation",
                "priority": "MEDIUM",
                "steps": [
                    {"action": "input", "by": "NAME", "value": analysis["forms"][0]["inputs"][0]["name"] if analysis["forms"][0]["inputs"] else "q", "text": "!@#$%^&*()_+{}|:\"<>?~`-=[];',./"}
                ]
            })
            tc_id += 1
        
        return edge_cases