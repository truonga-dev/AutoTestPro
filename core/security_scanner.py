# core/security_scanner.py
"""
Module quét lỗ hổng bảo mật tự động
====================================
"""

import re
import requests
from typing import List, Dict
from dataclasses import dataclass
from enum import Enum
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from loguru import logger


class VulnerabilityLevel(Enum):
    """Mức độ nghiêm trọng"""
    CRITICAL = "🔴 CRITICAL"
    HIGH = "🟠 HIGH"  
    MEDIUM = "🟡 MEDIUM"
    LOW = "🟢 LOW"
    INFO = "🔵 INFO"


@dataclass
class Vulnerability:
    """Chi tiết lỗ hổng"""
    name: str
    description: str
    level: VulnerabilityLevel
    location: str
    evidence: str
    recommendation: str
    cwe_id: str = ""
    
    def to_dict(self):
        """Chuyển thành dictionary để serialize JSON"""
        return {
            "name": self.name,
            "description": self.description,
            "level": self.level.value,
            "location": self.location,
            "evidence": self.evidence,
            "recommendation": self.recommendation,
            "cwe_id": self.cwe_id
        }


class SecurityScanner:
    """
    Công cụ quét lỗ hổng bảo mật
    
    Kiểm tra:
    - SQL Injection
    - Cross-Site Scripting (XSS)
    - CSRF Protection
    - Security Headers
    - Information Disclosure
    
    Usage:
        scanner = SecurityScanner("https://example.com")
        vulnerabilities = scanner.run_full_scan()
    """
    
    def __init__(self, target_url: str, config: dict = None):
        """
        Khởi tạo scanner
        
        Args:
            target_url: URL mục tiêu
            config: Cấu hình tùy chọn
        """
        self.target_url = target_url.rstrip('/')
        self.session = requests.Session()
        self.vulnerabilities: List[Vulnerability] = []
        
        # Cấu hình mặc định
        self.config = {
            "max_depth": 2,
            "timeout": 10,
            "user_agent": "AutoTestPro Security Scanner/2.0",
            "check_sqli": True,
            "check_xss": True,
            "check_csrf": True,
            "check_headers": True,
        }
        
        if config:
            self.config.update(config)
        
        self.session.headers.update({"User-Agent": self.config["user_agent"]})
        logger.info(f"🛡️ Security Scanner ready for {target_url}")
    
    def run_full_scan(self) -> List[Vulnerability]:
        """Chạy toàn bộ quét bảo mật"""
        logger.info("🔍 Starting full security scan...")
        
        # Kiểm tra kết nối
        try:
            response = self.session.get(self.target_url, timeout=10)
            logger.info(f"✅ Connected to {self.target_url} (Status: {response.status_code})")
        except Exception as e:
            logger.error(f"❌ Cannot connect to {self.target_url}: {e}")
            return self.vulnerabilities
        
        # Chạy các bài kiểm tra
        if self.config["check_headers"]:
            self.check_security_headers()
        
        if self.config["check_sqli"]:
            self.scan_sql_injection()
        
        if self.config["check_xss"]:
            self.scan_xss()
        
        if self.config["check_csrf"]:
            self.check_csrf_protection()
        
        # Sắp xếp theo mức độ
        severity_order = {
            VulnerabilityLevel.CRITICAL: 0,
            VulnerabilityLevel.HIGH: 1,
            VulnerabilityLevel.MEDIUM: 2,
            VulnerabilityLevel.LOW: 3,
            VulnerabilityLevel.INFO: 4
        }
        self.vulnerabilities.sort(key=lambda v: severity_order[v.level])
        
        logger.info(f"✅ Scan complete. Found {len(self.vulnerabilities)} vulnerabilities")
        return self.vulnerabilities
    
    def check_security_headers(self):
        """Kiểm tra các security headers"""
        logger.info("🔒 Checking security headers...")
        
        try:
            response = self.session.get(self.target_url, timeout=10)
            headers = response.headers
            
            # Các header bảo mật quan trọng
            required_headers = {
                "X-Content-Type-Options": {
                    "expected": "nosniff",
                    "description": "Ngăn MIME-type sniffing"
                },
                "X-Frame-Options": {
                    "expected": ["DENY", "SAMEORIGIN"],
                    "description": "Ngăn clickjacking"
                },
                "X-XSS-Protection": {
                    "expected": "1; mode=block",
                    "description": "Kích hoạt XSS filter"
                },
                "Strict-Transport-Security": {
                    "expected": None,  # Chỉ cần tồn tại
                    "description": "Bắt buộc HTTPS"
                },
                "Content-Security-Policy": {
                    "expected": None,
                    "description": "Ngăn chặn XSS và injection"
                },
                "Referrer-Policy": {
                    "expected": None,
                    "description": "Kiểm soát Referrer header"
                },
                "Permissions-Policy": {
                    "expected": None,
                    "description": "Giới hạn API trình duyệt"
                }
            }
            
            for header, info in required_headers.items():
                if header not in headers:
                    self.vulnerabilities.append(Vulnerability(
                        name=f"Missing {header}",
                        description=f"Thiếu header bảo mật: {info['description']}",
                        level=VulnerabilityLevel.MEDIUM,
                        location=self.target_url,
                        evidence=f"Header '{header}' không tồn tại trong response",
                        recommendation=f"Thêm header: {header}: {info.get('expected', 'appropriate value')}"
                    ))
                else:
                    logger.info(f"✅ {header}: {headers[header][:50]}...")
                    
        except Exception as e:
            logger.error(f"❌ Error checking headers: {e}")
    
    def scan_sql_injection(self):
        """Quét lỗ hổng SQL Injection"""
        logger.info("💉 Scanning for SQL Injection...")
        
        # Payloads test
        sqli_payloads = [
            "' OR '1'='1",
            "' OR 1=1 --",
            "admin' --",
            "' UNION SELECT NULL--",
            "1' AND 1=1 --",
        ]
        
        # Patterns phát hiện lỗi SQL
        error_patterns = [
            r"SQL syntax.*MySQL",
            r"Warning.*mysql_",
            r"PostgreSQL.*ERROR",
            r"Oracle.*ORA-[0-9]{5}",
            r"Microsoft OLE DB.*SQL Server",
            r"Unclosed quotation mark",
            r"SQLite.*error",
        ]
        
        # Tìm các form và URL parameters
        try:
            response = self.session.get(self.target_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            forms = soup.find_all('form')
            
            for form in forms[:5]:  # Giới hạn 5 form
                action = form.get('action', '')
                method = form.get('method', 'get').lower()
                form_url = urljoin(self.target_url, action)
                
                inputs = form.find_all(['input', 'textarea'])
                
                for input_field in inputs:
                    input_name = input_field.get('name')
                    if not input_name:
                        continue
                    
                    for payload in sqli_payloads[:3]:  # Test 3 payloads
                        try:
                            if method == 'post':
                                data = {input_name: payload}
                                resp = self.session.post(form_url, data=data, timeout=5)
                            else:
                                params = {input_name: payload}
                                resp = self.session.get(form_url, params=params, timeout=5)
                            
                            # Kiểm tra lỗi SQL trong response
                            for pattern in error_patterns:
                                if re.search(pattern, resp.text, re.IGNORECASE):
                                    self.vulnerabilities.append(Vulnerability(
                                        name="SQL Injection",
                                        description=f"SQL Injection trong parameter '{input_name}'",
                                        level=VulnerabilityLevel.CRITICAL,
                                        location=f"{form_url} -> {input_name}",
                                        evidence=f"Payload: {payload} - Pattern: {pattern}",
                                        recommendation="Sử dụng Prepared Statements hoặc Parameterized Queries",
                                        cwe_id="CWE-89"
                                    ))
                                    break
                        except:
                            continue
                            
        except Exception as e:
            logger.error(f"❌ SQLi scan error: {e}")
    
    def scan_xss(self):
        """Quét lỗ hổng Cross-Site Scripting"""
        logger.info("🔍 Scanning for XSS...")
        
        xss_payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "\"><script>alert('XSS')</script>",
        ]
        
        try:
            response = self.session.get(self.target_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            forms = soup.find_all('form')
            
            for form in forms[:5]:
                action = form.get('action', '')
                form_url = urljoin(self.target_url, action)
                method = form.get('method', 'get').lower()
                
                inputs = form.find_all('input')
                
                for input_field in inputs:
                    input_name = input_field.get('name')
                    if not input_name:
                        continue
                    
                    for payload in xss_payloads[:2]:
                        try:
                            if method == 'post':
                                data = {input_name: payload}
                                resp = self.session.post(form_url, data=data, timeout=5)
                            else:
                                params = {input_name: payload}
                                resp = self.session.get(form_url, params=params, timeout=5)
                            
                            if payload in resp.text:
                                self.vulnerabilities.append(Vulnerability(
                                    name="Cross-Site Scripting (XSS)",
                                    description=f"Reflected XSS trong parameter '{input_name}'",
                                    level=VulnerabilityLevel.HIGH,
                                    location=f"{form_url} -> {input_name}",
                                    evidence=f"Payload '{payload}' được phản hồi trong response",
                                    recommendation="Encode output, sử dụng CSP, validate input",
                                    cwe_id="CWE-79"
                                ))
                        except:
                            continue
                            
        except Exception as e:
            logger.error(f"❌ XSS scan error: {e}")
    
    def check_csrf_protection(self):
        """Kiểm tra CSRF protection"""
        logger.info("🔄 Checking CSRF protection...")
        
        try:
            response = self.session.get(self.target_url)
            soup = BeautifulSoup(response.text, 'html.parser')
            forms = soup.find_all('form')
            
            for form in forms:
                method = form.get('method', 'get').lower()
                if method == 'post':
                    # Tìm CSRF token
                    csrf_token = form.find('input', {
                        'name': re.compile(r'csrf|token|_token|nonce', re.I)
                    })
                    
                    if not csrf_token:
                        self.vulnerabilities.append(Vulnerability(
                            name="Missing CSRF Protection",
                            description=f"Form POST không có CSRF token",
                            level=VulnerabilityLevel.HIGH,
                            location=urljoin(self.target_url, form.get('action', '')),
                            evidence="Không tìm thấy CSRF token trong form",
                            recommendation="Thêm CSRF token cho tất cả form POST",
                            cwe_id="CWE-352"
                        ))
                    else:
                        logger.info(f"✅ CSRF token found: {csrf_token.get('name')}")
                        
        except Exception as e:
            logger.error(f"❌ CSRF check error: {e}")