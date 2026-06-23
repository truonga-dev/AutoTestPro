# core/web_tester.py
"""
Module kiểm thử web tự động
============================
Phiên bản: 2.0.0
"""

import time
import yaml
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from loguru import logger


class TestStatus(Enum):
    """Trạng thái test"""
    PASS = "✅ PASS"
    FAIL = "❌ FAIL"
    ERROR = "⚠️ ERROR"
    SKIP = "⏭️ SKIP"


@dataclass
class TestStep:
    """Một bước trong test case"""
    step_number: int = 0
    action: str = ""
    description: str = ""
    expected: str = ""
    actual: str = ""
    status: TestStatus = TestStatus.SKIP
    screenshot: str = ""
    execution_time: float = 0.0


@dataclass
class TestCase:
    """Một test case hoàn chỉnh"""
    test_id: str = ""
    test_name: str = ""
    category: str = "General"
    priority: str = "MEDIUM"
    steps: List[TestStep] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    created_by: str = "AutoTestPro"
    created_date: str = field(default_factory=lambda: datetime.now().isoformat())
    
    @property
    def is_passed(self) -> bool:
        """Kiểm tra test case có pass không"""
        return all(step.status == TestStatus.PASS for step in self.steps if step.status != TestStatus.SKIP)
    
    @property
    def total_steps(self) -> int:
        """Tổng số bước"""
        return len(self.steps)
    
    @property
    def passed_steps(self) -> int:
        """Số bước đã pass"""
        return sum(1 for step in self.steps if step.status == TestStatus.PASS)
    
    @property
    def failed_steps(self) -> int:
        """Số bước fail"""
        return sum(1 for step in self.steps if step.status == TestStatus.FAIL)


class WebTester:
    """
    Công cụ kiểm thử web tự động
    
    Features:
    - Functional Testing
    - UI Testing
    - Form Validation
    - Responsive Design Testing
    - Screenshot Capture
    - Detailed Logging
    
    Usage:
        tester = WebTester("config.yaml")
        tester.setup_browser()
        tester.navigate_to("https://example.com")
        # ... perform tests ...
        tester.cleanup()
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        """Khởi tạo WebTester với file cấu hình"""
        self.config = self._load_config(config_path)
        self.driver = None
        self.wait = None
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)
        
        # Cấu hình logger
        logger.add(
            "logs/web_tester_{time}.log",
            rotation="100 MB",
            retention="10 days",
            level="DEBUG"
        )
        logger.info("🚀 WebTester initialized successfully")
    
    def _load_config(self, config_path: str) -> dict:
        """Load file cấu hình YAML"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file {config_path} not found. Using defaults.")
            return self._get_default_config()
    
    def _get_default_config(self) -> dict:
        """Cấu hình mặc định"""
        return {
            "testing": {
                "browser": "chrome",
                "headless": False,
                "timeout": 30,
                "retry_count": 3,
                "screenshot_on_failure": True
            },
            "web": {
                "base_url": "https://www.google.com"
            }
        }
    
    def setup_browser(self, browser_type: str = None):
        """
        Khởi tạo trình duyệt
        
        Args:
            browser_type: chrome, firefox, hoặc edge
        """
        browser = browser_type or self.config["testing"].get("browser", "chrome")
        headless = self.config["testing"].get("headless", False)
        timeout = self.config["testing"].get("timeout", 30)
        
        logger.info(f"🌐 Setting up {browser} browser (headless={headless})...")
        
        try:
            if browser.lower() == "chrome":
                options = webdriver.ChromeOptions()
                
                if headless:
                    options.add_argument("--headless=new")
                
                # Các options cần thiết
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--disable-gpu")
                options.add_argument("--window-size=1920,1080")
                options.add_argument("--disable-notifications")
                
                # Tránh bị phát hiện là automation
                options.add_experimental_option("excludeSwitches", ["enable-automation"])
                options.add_experimental_option('useAutomationExtension', False)
                
                # Sử dụng webdriver-manager để tự động tải ChromeDriver
                service = ChromeService(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                
            elif browser.lower() == "firefox":
                from selenium.webdriver.firefox.service import Service as FirefoxService
                from webdriver_manager.firefox import GeckoDriverManager
                
                options = webdriver.FirefoxOptions()
                if headless:
                    options.add_argument("--headless")
                
                service = FirefoxService(GeckoDriverManager().install())
                self.driver = webdriver.Firefox(service=service, options=options)
                
            elif browser.lower() == "edge":
                from selenium.webdriver.edge.service import Service as EdgeService
                from webdriver_manager.microsoft import EdgeChromiumDriverManager
                
                options = webdriver.EdgeOptions()
                if headless:
                    options.add_argument("--headless")
                
                service = EdgeService(EdgeChromiumDriverManager().install())
                self.driver = webdriver.Edge(service=service, options=options)
            
            else:
                raise ValueError(f"Browser {browser} không được hỗ trợ")
            
            # Set timeout
            self.wait = WebDriverWait(self.driver, timeout)
            
            logger.info("✅ Browser ready")
            
        except Exception as e:
            logger.error(f"❌ Failed to setup browser: {e}")
            raise
    
    def navigate_to(self, url: str = None):
        """
        Điều hướng đến URL
        
        Args:
            url: URL cần test (nếu None sẽ dùng base_url từ config)
        """
        target_url = url or self.config["web"].get("base_url", "https://www.google.com")
        logger.info(f"🔗 Navigating to: {target_url}")
        
        try:
            self.driver.get(target_url)
            logger.info(f"✅ Page loaded: {self.driver.title}")
        except Exception as e:
            logger.error(f"❌ Failed to load {target_url}: {e}")
            raise
    
    def find_element_safe(self, by: By, value: str, timeout: int = None) -> Optional:
        """
        Tìm element an toàn với retry mechanism
        
        Args:
            by: Phương thức tìm kiếm (By.ID, By.CLASS_NAME, etc.)
            value: Giá trị cần tìm
            timeout: Thời gian chờ (giây)
            
        Returns:
            WebElement nếu tìm thấy, None nếu không
        """
        timeout = timeout or self.config["testing"].get("timeout", 30)
        retry_count = self.config["testing"].get("retry_count", 3)
        
        for attempt in range(retry_count):
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((by, value))
                )
                logger.debug(f"✅ Found element: {value} (attempt {attempt + 1})")
                return element
            except TimeoutException:
                if attempt < retry_count - 1:
                    logger.warning(f"⏳ Retry {attempt + 2}/{retry_count} for: {value}")
                    time.sleep(1)
                else:
                    logger.error(f"❌ Element not found: {value} after {retry_count} attempts")
                    raise
    
    def click_element(self, by: By, value: str, description: str = "") -> TestStep:
        """
        Click vào element
        
        Args:
            by: Phương thức tìm kiếm
            value: Giá trị cần tìm
            description: Mô tả hành động
            
        Returns:
            TestStep: Kết quả của bước test
        """
        start_time = time.time()
        step = TestStep(
            action="CLICK",
            description=description or f"Click on {value}",
            expected=f"Element {value} clicked successfully"
        )
        
        try:
            element = self.find_element_safe(by, value)
            # Scroll vào view nếu cần
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)  # Đợi scroll hoàn tất
            element.click()
            
            step.actual = "Clicked successfully"
            step.status = TestStatus.PASS
            logger.info(f"✅ {step.description}")
            
        except Exception as e:
            step.actual = f"Error: {str(e)}"
            step.status = TestStatus.FAIL
            step.screenshot = self._take_screenshot(f"click_error_{value}")
            logger.error(f"❌ {step.description}: {e}")
        
        step.execution_time = time.time() - start_time
        return step
    
    def input_text(self, by: By, value: str, text: str, description: str = "") -> TestStep:
        """
        Nhập text vào input field
        
        Args:
            by: Phương thức tìm kiếm
            value: Giá trị cần tìm
            text: Text cần nhập
            description: Mô tả hành động
            
        Returns:
            TestStep: Kết quả của bước test
        """
        start_time = time.time()
        step = TestStep(
            action="INPUT",
            description=description or f"Input '{text}' into {value}",
            expected=f"Text '{text}' entered successfully"
        )
        
        try:
            element = self.find_element_safe(by, value)
            element.clear()
            element.send_keys(text)
            
            # Verify text đã được nhập
            actual_value = element.get_attribute("value")
            if actual_value == text:
                step.actual = f"Text entered: {text}"
                step.status = TestStatus.PASS
                logger.info(f"✅ {step.description}")
            else:
                step.actual = f"Text mismatch: expected '{text}', got '{actual_value}'"
                step.status = TestStatus.FAIL
                logger.warning(f"⚠️ {step.description}")
                
        except Exception as e:
            step.actual = f"Error: {str(e)}"
            step.status = TestStatus.FAIL
            step.screenshot = self._take_screenshot(f"input_error_{value}")
            logger.error(f"❌ {step.description}: {e}")
        
        step.execution_time = time.time() - start_time
        return step
    
    def verify_element(self, by: By, value: str, description: str = "") -> TestStep:
        """
        Kiểm tra element tồn tại và hiển thị
        
        Args:
            by: Phương thức tìm kiếm
            value: Giá trị cần tìm
            description: Mô tả
            
        Returns:
            TestStep: Kết quả kiểm tra
        """
        start_time = time.time()
        step = TestStep(
            action="VERIFY",
            description=description or f"Verify {value} exists",
            expected=f"Element {value} exists and is visible"
        )
        
        try:
            element = self.find_element_safe(by, value)
            is_displayed = element.is_displayed()
            
            step.actual = f"Element exists and is {'visible' if is_displayed else 'hidden'}"
            step.status = TestStatus.PASS if is_displayed else TestStatus.FAIL
            logger.info(f"✅ {step.description}")
            
        except Exception as e:
            step.actual = f"Element not found: {str(e)}"
            step.status = TestStatus.FAIL
            step.screenshot = self._take_screenshot(f"verify_fail_{value}")
            logger.error(f"❌ {step.description}: {e}")
        
        step.execution_time = time.time() - start_time
        return step
    
    def get_text(self, by: By, value: str) -> str:
        """
        Lấy text từ element
        
        Args:
            by: Phương thức tìm kiếm
            value: Giá trị cần tìm
            
        Returns:
            str: Text của element
        """
        try:
            element = self.find_element_safe(by, value)
            return element.text
        except:
            return ""
    
    def _take_screenshot(self, name: str) -> str:
        """
        Chụp màn hình
        
        Args:
            name: Tên file screenshot
            
        Returns:
            str: Đường dẫn đến file screenshot
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        filepath = self.screenshots_dir / filename
        
        try:
            self.driver.save_screenshot(str(filepath))
            logger.debug(f"📸 Screenshot saved: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"❌ Screenshot failed: {e}")
            return ""
    
    def cleanup(self):
        """Dọn dẹp và đóng trình duyệt"""
        if self.driver:
            logger.info("🧹 Closing browser...")
            try:
                self.driver.quit()
                logger.info("✅ Browser closed")
            except Exception as e:
                logger.error(f"❌ Error closing browser: {e}")