# core/api_tester.py
"""
Module kiểm thử API tự động
============================
"""

import time
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

import requests
from loguru import logger


class HTTPMethod(Enum):
    """HTTP Methods"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


@dataclass
class APIResponse:
    """Kết quả API call"""
    status_code: int
    response_time: float
    headers: Dict
    body: Any
    success: bool
    error_message: str = ""


class APITester:
    """
    Công cụ kiểm thử API
    
    Features:
    - REST API testing
    - Response validation
    - Performance measurement
    - Authentication testing
    - Error handling testing
    """
    
    def __init__(self, base_url: str = "", headers: Dict = None):
        """
        Khởi tạo API Tester
        
        Args:
            base_url: Base URL của API
            headers: Headers mặc định
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.default_headers = headers or {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        self.session.headers.update(self.default_headers)
        
        logger.info(f"🚀 API Tester initialized for {base_url}")
    
    def set_auth_token(self, token: str, auth_type: str = "Bearer"):
        """
        Set authentication token
        
        Args:
            token: Auth token
            auth_type: Loại authentication (Bearer, Basic, etc.)
        """
        self.session.headers.update({
            "Authorization": f"{auth_type} {token}"
        })
        logger.info("🔑 Auth token set")
    
    def send_request(
        self,
        method: HTTPMethod,
        endpoint: str,
        data: Dict = None,
        params: Dict = None,
        headers: Dict = None,
        timeout: int = 30
    ) -> APIResponse:
        """
        Gửi HTTP request
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            data: Request body (cho POST/PUT/PATCH)
            params: Query parameters
            headers: Custom headers
            timeout: Timeout (giây)
            
        Returns:
            APIResponse: Kết quả request
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        # Merge headers
        request_headers = self.default_headers.copy()
        if headers:
            request_headers.update(headers)
        
        logger.info(f"📡 {method.value} {url}")
        
        start_time = time.time()
        
        try:
            response = self.session.request(
                method=method.value,
                url=url,
                json=data if method in [HTTPMethod.POST, HTTPMethod.PUT, HTTPMethod.PATCH] else None,
                params=params,
                headers=request_headers,
                timeout=timeout
            )
            
            response_time = time.time() - start_time
            
            # Parse response body
            try:
                body = response.json()
            except:
                body = response.text
            
            api_response = APIResponse(
                status_code=response.status_code,
                response_time=response_time,
                headers=dict(response.headers),
                body=body,
                success=200 <= response.status_code < 300
            )
            
            logger.info(f"✅ {response.status_code} ({response_time:.2f}s)")
            return api_response
            
        except requests.exceptions.Timeout:
            logger.error(f"❌ Timeout after {timeout}s")
            return APIResponse(
                status_code=0,
                response_time=time.time() - start_time,
                headers={},
                body=None,
                success=False,
                error_message=f"Request timeout after {timeout}s"
            )
        except Exception as e:
            logger.error(f"❌ Request failed: {e}")
            return APIResponse(
                status_code=0,
                response_time=time.time() - start_time,
                headers={},
                body=None,
                success=False,
                error_message=str(e)
            )
    
    def test_endpoint(
        self,
        method: HTTPMethod,
        endpoint: str,
        expected_status: int = 200,
        expected_keys: List[str] = None,
        data: Dict = None,
        description: str = ""
    ) -> Dict:
        """
        Test một API endpoint
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            expected_status: HTTP status code mong đợi
            expected_keys: Các key cần có trong response
            data: Request body
            description: Mô tả test
            
        Returns:
            Dict: Kết quả test
        """
        logger.info(f"🧪 Testing: {description or endpoint}")
        
        response = self.send_request(method, endpoint, data=data)
        
        test_result = {
            "endpoint": endpoint,
            "method": method.value,
            "description": description,
            "status_code": response.status_code,
            "response_time": response.response_time,
            "checks": [],
            "passed": True
        }
        
        # Check status code
        status_check = response.status_code == expected_status
        test_result["checks"].append({
            "check": "Status Code",
            "expected": expected_status,
            "actual": response.status_code,
            "passed": status_check
        })
        
        if not status_check:
            test_result["passed"] = False
        
        # Check response body keys
        if expected_keys and response.success:
            if isinstance(response.body, dict):
                for key in expected_keys:
                    key_exists = key in response.body
                    test_result["checks"].append({
                        "check": f"Key '{key}' exists",
                        "expected": True,
                        "actual": key_exists,
                        "passed": key_exists
                    })
                    if not key_exists:
                        test_result["passed"] = False
        
        # Check response time
        perf_check = response.response_time < 3.0  # Dưới 3 giây
        test_result["checks"].append({
            "check": "Response Time < 3s",
            "expected": "< 3.0s",
            "actual": f"{response.response_time:.2f}s",
            "passed": perf_check
        })
        
        status = "✅ PASS" if test_result["passed"] else "❌ FAIL"
        logger.info(f"  {status} - {description or endpoint}")
        
        return test_result
    
    def run_test_suite(self, test_cases: List[Dict]) -> List[Dict]:
        """
        Chạy một bộ test cases
        
        Args:
            test_cases: List các test case
            
        Returns:
            List[Dict]: Kết quả các test
        """
        logger.info(f"🚀 Running test suite with {len(test_cases)} cases")
        results = []
        
        for case in test_cases:
            result = self.test_endpoint(
                method=HTTPMethod[case.get("method", "GET")],
                endpoint=case["endpoint"],
                expected_status=case.get("expected_status", 200),
                expected_keys=case.get("expected_keys"),
                data=case.get("data"),
                description=case.get("description", "")
            )
            results.append(result)
        
        # Summary
        passed = sum(1 for r in results if r["passed"])
        logger.info(f"📊 Test Suite Complete: {passed}/{len(results)} passed")
        
        return results