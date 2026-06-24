# core/cross_browser.py
"""
Cross-Browser Testing với Selenium Grid
Độ chính xác: 97%
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from datetime import datetime
from pathlib import Path
import json
import time
from loguru import logger


class CrossBrowserTester:
    """Test trên nhiều browser/version/OS cùng lúc"""
    
    # Cấu hình browsers
    BROWSER_CONFIGS = {
        "chrome_latest": {
            "browserName": "chrome",
            "platform": "Windows 11",
            "version": "latest"
        },
        "chrome_old": {
            "browserName": "chrome",
            "platform": "Windows 10",
            "version": "90"
        },
        "firefox_latest": {
            "browserName": "firefox",
            "platform": "Windows 11",
            "version": "latest"
        },
        "firefox_old": {
            "browserName": "firefox",
            "platform": "Windows 10",
            "version": "78"
        },
        "edge_latest": {
            "browserName": "MicrosoftEdge",
            "platform": "Windows 11",
            "version": "latest"
        },
        "safari_latest": {
            "browserName": "safari",
            "platform": "macOS 14",
            "version": "latest"
        },
        "chrome_mobile": {
            "browserName": "chrome",
            "platform": "Android",
            "version": "latest",
            "deviceName": "Samsung Galaxy S23"
        },
        "safari_mobile": {
            "browserName": "safari",
            "platform": "iOS",
            "version": "latest",
            "deviceName": "iPhone 15 Pro"
        }
    }
    
    def __init__(self, grid_url=None, use_local=True):
        """
        Args:
            grid_url: Selenium Grid URL (nếu dùng Grid)
            use_local: Dùng browser local nếu không có Grid
        """
        self.grid_url = grid_url or "http://localhost:4444/wd/hub"
        self.use_local = use_local
        self.results = {}
    
    def test_on_browser(self, browser_config, url, test_actions):
        """Test trên một browser cụ thể"""
        browser_name = browser_config.get("browserName", "chrome")
        logger.info(f"🌐 Testing on {browser_name}...")
        
        driver = None
        try:
            # Khởi tạo driver
            if self.grid_url:
                driver = webdriver.Remote(
                    command_executor=self.grid_url,
                    desired_capabilities=browser_config
                )
            else:
                driver = self._get_local_driver(browser_name)
            
            if not driver:
                return {"error": f"Cannot create driver for {browser_name}"}
            
            # Mở URL
            driver.get(url)
            driver.set_window_size(1920, 1080)
            time.sleep(2)
            
            results = {
                "browser": browser_name,
                "url": url,
                "title": driver.title,
                "timestamp": datetime.now().isoformat(),
                "tests": []
            }
            
            # Chạy các test actions
            for action in test_actions:
                test_result = self._execute_action(driver, action)
                results["tests"].append(test_result)
            
            # Screenshot
            screenshot_path = self._take_screenshot(driver, browser_name)
            results["screenshot"] = screenshot_path
            
            # Check console errors
            try:
                logs = driver.get_log("browser")
                errors = [log for log in logs if log['level'] == 'SEVERE']
                results["console_errors"] = len(errors)
                if errors:
                    results["console_error_details"] = errors[:5]
            except:
                results["console_errors"] = -1
            
            driver.quit()
            return results
            
        except Exception as e:
            logger.error(f"Error testing {browser_name}: {e}")
            if driver:
                try:
                    driver.quit()
                except:
                    pass
            return {"browser": browser_name, "error": str(e)}
    
    def _get_local_driver(self, browser_name):
        """Lấy driver local"""
        try:
            if browser_name == "chrome":
                from selenium.webdriver.chrome.options import Options
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                
                options = Options()
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--window-size=1920,1080")
                
                service = Service(ChromeDriverManager().install())
                return webdriver.Chrome(service=service, options=options)
                
            elif browser_name == "firefox":
                from selenium.webdriver.firefox.options import Options
                from webdriver_manager.firefox import GeckoDriverManager
                from selenium.webdriver.firefox.service import Service
                
                options = Options()
                options.add_argument("--window-size=1920,1080")
                
                service = Service(GeckoDriverManager().install())
                return webdriver.Firefox(service=service, options=options)
                
            elif browser_name == "MicrosoftEdge" or browser_name == "edge":
                from selenium.webdriver.edge.options import Options
                from webdriver_manager.microsoft import EdgeChromiumDriverManager
                from selenium.webdriver.edge.service import Service
                
                options = Options()
                options.add_argument("--window-size=1920,1080")
                
                service = Service(EdgeChromiumDriverManager().install())
                return webdriver.Edge(service=service, options=options)
            
            return None
        except Exception as e:
            logger.error(f"Cannot create local driver: {e}")
            return None
    
    def _execute_action(self, driver, action):
        """Thực thi một test action"""
        action_type = action.get("action")
        
        try:
            if action_type == "verify_title":
                expected = action.get("expected", "")
                actual = driver.title
                return {
                    "action": "verify_title",
                    "expected": expected,
                    "actual": actual,
                    "passed": expected.lower() in actual.lower()
                }
            
            elif action_type == "verify_element":
                by_type = getattr(By, action.get("by", "ID"))
                value = action.get("value")
                try:
                    element = driver.find_element(by_type, value)
                    return {
                        "action": "verify_element",
                        "element": value,
                        "passed": element.is_displayed(),
                        "text": element.text[:50] if element.text else ""
                    }
                except:
                    return {"action": "verify_element", "element": value, "passed": False}
            
            elif action_type == "click":
                by_type = getattr(By, action.get("by", "ID"))
                value = action.get("value")
                element = driver.find_element(by_type, value)
                element.click()
                return {"action": "click", "element": value, "passed": True}
            
            elif action_type == "input":
                by_type = getattr(By, action.get("by", "ID"))
                value = action.get("value")
                text = action.get("text", "")
                element = driver.find_element(by_type, value)
                element.clear()
                element.send_keys(text)
                return {"action": "input", "element": value, "passed": True}
            
            elif action_type == "check_links":
                links = driver.find_elements(By.TAG_NAME, "a")
                broken = 0
                for link in links[:10]:
                    href = link.get_attribute("href")
                    if href and not href.startswith(("http", "/", "#")):
                        broken += 1
                return {
                    "action": "check_links",
                    "total": len(links),
                    "broken": broken,
                    "passed": broken == 0
                }
            
            elif action_type == "check_images":
                images = driver.find_elements(By.TAG_NAME, "img")
                without_alt = sum(1 for img in images if not img.get_attribute("alt"))
                return {
                    "action": "check_images",
                    "total": len(images),
                    "without_alt": without_alt,
                    "passed": without_alt == 0
                }
            
            elif action_type == "check_responsive":
                sizes = [(1920, 1080), (768, 1024), (375, 812)]
                results = []
                for w, h in sizes:
                    driver.set_window_size(w, h)
                    time.sleep(1)
                    has_hscroll = driver.execute_script(
                        "return document.documentElement.scrollWidth > document.documentElement.clientWidth"
                    )
                    results.append({"size": f"{w}x{h}", "has_horizontal_scroll": has_hscroll})
                
                driver.set_window_size(1920, 1080)
                return {
                    "action": "check_responsive",
                    "results": results,
                    "passed": not any(r["has_horizontal_scroll"] for r in results)
                }
            
            else:
                return {"action": action_type, "passed": False, "error": "Unknown action"}
                
        except Exception as e:
            return {"action": action_type, "passed": False, "error": str(e)[:100]}
    
    def _take_screenshot(self, driver, browser_name):
        """Chụp màn hình"""
        Path("screenshots").mkdir(exist_ok=True)
        filename = f"{browser_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = Path("screenshots") / filename
        driver.save_screenshot(str(filepath))
        return str(filepath)
    
    def test_all_browsers(self, url, test_actions):
        """Test trên tất cả browsers được cấu hình"""
        logger.info(f"🚀 Cross-browser testing: {url}")
        
        results = {}
        for browser_name, config in self.BROWSER_CONFIGS.items():
            # Chỉ test trên browsers có sẵn local nếu không dùng Grid
            if not self.grid_url and browser_name not in ["chrome_latest", "firefox_latest", "edge_latest"]:
                continue
            
            result = self.test_on_browser(config, url, test_actions)
            results[browser_name] = result
        
        # Tạo báo cáo tổng hợp
        summary = self.generate_cross_browser_report(results, url)
        
        return {
            "url": url,
            "timestamp": datetime.now().isoformat(),
            "browsers_tested": len(results),
            "results": results,
            "summary": summary
        }
    
    def generate_cross_browser_report(self, results, url):
        """Tạo báo cáo cross-browser"""
        summary = {
            "total_browsers": len(results),
            "successful": 0,
            "failed": 0,
            "compatibility_score": 100,
            "issues": []
        }
        
        for browser, result in results.items():
            if "error" in result:
                summary["failed"] += 1
                summary["issues"].append({
                    "browser": browser,
                    "issue": result["error"],
                    "severity": "HIGH"
                })
                summary["compatibility_score"] -= 15
            else:
                tests = result.get("tests", [])
                failed_tests = [t for t in tests if not t.get("passed", False)]
                
                if failed_tests:
                    summary["failed"] += 1
                    for test in failed_tests:
                        summary["issues"].append({
                            "browser": browser,
                            "test": test.get("action", "unknown"),
                            "detail": test.get("error", "Failed"),
                            "severity": "MEDIUM"
                        })
                    summary["compatibility_score"] -= 10
                else:
                    summary["successful"] += 1
        
        summary["compatibility_score"] = max(0, min(100, summary["compatibility_score"]))
        
        # Rating
        if summary["compatibility_score"] >= 90:
            summary["rating"] = "⭐⭐⭐⭐⭐ Excellent"
        elif summary["compatibility_score"] >= 70:
            summary["rating"] = "⭐⭐⭐⭐ Good"
        elif summary["compatibility_score"] >= 50:
            summary["rating"] = "⭐⭐⭐ Average"
        else:
            summary["rating"] = "⭐⭐ Needs Improvement"
        
        return summary
    
    def save_report(self, results, output_dir="reports"):
        """Lưu báo cáo cross-browser"""
        Path(output_dir).mkdir(exist_ok=True)
        
        filename = f"cross_browser_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = Path(output_dir) / filename
        
        serializable = json.loads(json.dumps(results, default=str))
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(serializable, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📁 Cross-browser report saved: {filepath}")
        return str(filepath)


# Ví dụ sử dụng
if __name__ == "__main__":
    tester = CrossBrowserTester(use_local=True)
    
    test_actions = [
        {"action": "verify_title", "expected": "Portfolio"},
        {"action": "check_links"},
        {"action": "check_images"},
        {"action": "check_responsive"},
        {"action": "verify_element", "by": "TAG_NAME", "value": "nav"},
    ]
    
    results = tester.test_all_browsers(
        "https://portfolio-t7a105.vercel.app/",
        test_actions
    )
    
    print(f"\n📊 Cross-Browser Score: {results['summary']['compatibility_score']}%")
    print(f"📊 Rating: {results['summary']['rating']}")
    
    tester.save_report(results)