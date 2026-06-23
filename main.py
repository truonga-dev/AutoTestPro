#!/usr/bin/env python3
"""
AutoTestPro - Công Cụ Kiểm Thử Tự Động Toàn Diện
=================================================
Phiên bản: 2.0.0

Module chính - Entry point của ứng dụng
Hỗ trợ: CLI Mode & GUI Mode
"""

import sys
import os
from pathlib import Path

# Thêm thư mục gốc vào sys.path
sys.path.insert(0, str(Path(__file__).parent))

from loguru import logger
import yaml


def setup_logging():
    """Cấu hình logging"""
    # Tạo thư mục logs nếu chưa tồn tại
    Path("logs").mkdir(exist_ok=True)
    
    # Xóa handler mặc định
    logger.remove()
    
    # Log ra console với màu sắc
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO",
        colorize=True
    )
    
    # Log ra file
    logger.add(
        "logs/autotestpro_{time:YYYY-MM-DD}.log",
        rotation="100 MB",
        retention="30 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        encoding="utf-8"
    )


def check_environment():
    """Kiểm tra môi trường và dependencies"""
    logger.info("🔍 Kiểm tra môi trường...")
    
    # Danh sách modules cần thiết
    required_modules = {
        'selenium': 'selenium',
        'requests': 'requests', 
        'bs4': 'beautifulsoup4',
        'yaml': 'pyyaml',
        'loguru': 'loguru',
        'pandas': 'pandas',
        'jinja2': 'jinja2',
        'webdriver_manager': 'webdriver-manager'
    }
    
    missing_modules = []
    
    for import_name, package_name in required_modules.items():
        try:
            __import__(import_name)
            logger.debug(f"  ✅ {package_name}")
        except ImportError:
            missing_modules.append(package_name)
            logger.error(f"  ❌ {package_name} - CHƯA CÀI ĐẶT")
    
    if missing_modules:
        print("\n" + "="*70)
        print("⚠️  THIẾU CÁC THƯ VIỆN CẦN THIẾT!")
        print("="*70)
        print("\n📦 Cách cài đặt:")
        print("\n1. Đảm bảo bạn đã kích hoạt virtual environment:")
        print("   Windows: venv\\Scripts\\activate")
        print("   Linux:   source venv/bin/activate")
        print("\n2. Cài đặt tất cả dependencies:")
        print("   pip install -r requirements.txt")
        print("\n3. Hoặc cài từng thư viện:")
        for module in missing_modules:
            print(f"   pip install {module}")
        print("\n" + "="*70)
        return False
    
    # Kiểm tra Chrome
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager
        
        logger.info("  ✅ ChromeDriver sẵn sàng")
    except Exception as e:
        logger.warning(f"  ⚠️ ChromeDriver issue: {e}")
    
    logger.info("✅ Môi trường đã sẵn sàng!")
    return True


def check_gui_dependencies():
    """Kiểm tra dependencies cho GUI mode"""
    try:
        import PyQt6
        return True
    except ImportError:
        return False


def show_banner():
    """Hiển thị banner chào mừng"""
    banner = r"""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║     █████╗ ██╗   ██╗████████╗ ██████╗                    ║
    ║    ██╔══██╗██║   ██║╚══██╔══╝██╔═══██╗                   ║
    ║    ███████║██║   ██║   ██║   ██║   ██║                   ║
    ║    ██╔══██║██║   ██║   ██║   ██║   ██║                   ║
    ║    ██║  ██║╚██████╔╝   ██║   ╚██████╔╝                   ║
    ║    ╚═╝  ╚═╝ ╚═════╝    ╚═╝    ╚═════╝                    ║
    ║                                                          ║
    ║  ████████╗███████╗███████╗████████╗                      ║
    ║  ╚══██╔══╝██╔════╝██╔════╝╚══██╔══╝                      ║
    ║     ██║   █████╗  ███████╗   ██║                         ║
    ║     ██║   ██╔══╝  ╚════██║   ██║                         ║
    ║     ██║   ███████╗███████║   ██║                         ║
    ║     ╚═╝   ╚══════╝╚══════╝   ╚═╝                         ║
    ║                                                          ║
    ║  ██████╗ ██████╗  ██████╗                                ║
    ║  ██╔══██╗██╔══██╗██╔═══██╗                               ║
    ║  ██████╔╝██████╔╝██║   ██║                               ║
    ║  ██╔═══╝ ██╔══██╗██║   ██║                               ║
    ║  ██║     ██║  ██║╚██████╔╝                               ║
    ║  ╚═╝     ╚═╝  ╚═╝ ╚═════╝                                ║
    ║                                                          ║
    ║       CÔNG CỤ KIỂM THỬ TỰ ĐỘNG TOÀN DIỆN                 ║
    ║                Version 2.0.0                              ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def show_help():
    """Hiển thị hướng dẫn sử dụng"""
    help_text = """
╔═══════════════════════════════════════════════════════════════╗
║                   HƯỚNG DẪN SỬ DỤNG                          ║
╚═══════════════════════════════════════════════════════════════╝

📌 CÁCH CHẠY:
  python main.py              # Tự động chọn GUI hoặc CLI
  python main.py --cli        # Chế độ dòng lệnh
  python main.py --gui        # Chế độ giao diện đồ họa
  python main.py --help       # Xem hướng dẫn này

📌 CÁC CHỨC NĂNG CHÍNH:

  1. KIỂM THỬ WEB (Functional Testing)
     - Kiểm tra form đăng nhập
     - Kiểm tra validation
     - Kiểm tra navigation
     - Screenshot tự động

  2. QUÉT BẢO MẬT (Security Scanning)
     - SQL Injection detection
     - XSS detection
     - CSRF protection check
     - Security headers check

  3. KIỂM THỬ HIỆU NĂNG
     - Đo thời gian tải trang
     - Memory monitoring
     - API response time

  4. CHẠY TEST MẪU
     - Test cases có sẵn
     - Dễ dàng tùy chỉnh

📌 CẤU HÌNH:
  - Chỉnh sửa config.yaml để thay đổi cài đặt
  - Test cases lưu trong thư mục tests/
  - Báo cáo lưu trong thư mục reports/
  - Screenshots lưu trong screenshots/
  - Logs lưu trong thư mục logs/

📌 VÍ DỤ TEST CASE:
  {
    "test_id": "TC001",
    "test_name": "Đăng nhập thành công",
    "category": "Authentication",
    "priority": "HIGH",
    "steps": [
      {"action": "navigate", "url": "https://example.com/login"},
      {"action": "input", "by": "id", "value": "username", "text": "admin"},
      {"action": "input", "by": "id", "value": "password", "text": "pass123"},
      {"action": "click", "by": "id", "value": "login-btn"},
      {"action": "verify", "by": "id", "value": "dashboard"}
    ]
  }

📌 CẦN HỖ TRỢ?
  - GitHub: https://github.com/your-username/AutoTestPro
  - Email: your-email@example.com
  - Tạo Issue trên GitHub

╔═══════════════════════════════════════════════════════════════╗
║  HAPPY TESTING! 🚀                                          ║
╚═══════════════════════════════════════════════════════════════╝
    """
    print(help_text)


def run_functional_test():
    """Chạy kiểm thử chức năng web"""
    from core.web_tester import WebTester
    from selenium.webdriver.common.by import By
    
    print("\n" + "="*60)
    print("🌐 KIỂM THỬ CHỨC NĂNG WEB")
    print("="*60)
    
    url = input("\n👉 Nhập URL cần test (Enter để dùng https://example.com): ").strip()
    if not url:
        url = "https://example.com"
    
    print("\n⏳ Đang khởi tạo trình duyệt...")
    tester = WebTester("config.yaml")
    
    try:
        tester.setup_browser()
        tester.navigate_to(url)
        
        print(f"""
✅ Trình duyệt đã mở: {url}

📋 CÁC THAO TÁC CÓ THỂ THỰC HIỆN:
  
  1. Kiểm tra element bằng ID
  2. Kiểm tra element bằng Class
  3. Kiểm tra element bằng CSS Selector
  4. Test form đăng nhập
  5. Chụp màn hình
  6. Quay lại menu chính
  
  💡 Tip: Mở Developer Tools (F12) để xem cấu trúc HTML
        """)
        
        while True:
            choice = input("\n👉 Chọn thao tác (1-6): ").strip()
            
            if choice == "1":
                element_id = input("Nhập ID của element: ").strip()
                try:
                    step = tester.verify_element(By.ID, element_id)
                    print(f"\n{step.status.value}")
                    print(f"Mô tả: {step.description}")
                    print(f"Kết quả: {step.actual}")
                    print(f"Thời gian: {step.execution_time:.2f}s")
                except Exception as e:
                    print(f"❌ Lỗi: {e}")
            
            elif choice == "2":
                class_name = input("Nhập Class của element: ").strip()
                try:
                    step = tester.verify_element(By.CLASS_NAME, class_name)
                    print(f"\n{step.status.value}")
                    print(f"Kết quả: {step.actual}")
                except Exception as e:
                    print(f"❌ Lỗi: {e}")
            
            elif choice == "3":
                selector = input("Nhập CSS Selector: ").strip()
                try:
                    step = tester.verify_element(By.CSS_SELECTOR, selector)
                    print(f"\n{step.status.value}")
                    print(f"Kết quả: {step.actual}")
                except Exception as e:
                    print(f"❌ Lỗi: {e}")
            
            elif choice == "4":
                print("\n🧪 TEST FORM ĐĂNG NHẬP")
                user_field = input("ID/Name của field username (mặc định: username): ").strip() or "username"
                pass_field = input("ID/Name của field password (mặc định: password): ").strip() or "password"
                btn_field = input("ID/Name của nút login (mặc định: login-button): ").strip() or "login-button"
                username = input("Username test: ").strip() or "admin"
                password = input("Password test: ").strip() or "password"
                
                print("\n⏳ Đang test...")
                
                step1 = tester.input_text(By.ID, user_field, username, f"Nhập username: {username}")
                print(f"Step 1: {step1.status.value}")
                
                step2 = tester.input_text(By.ID, pass_field, password, "Nhập password")
                print(f"Step 2: {step2.status.value}")
                
                step3 = tester.click_element(By.ID, btn_field, "Click nút đăng nhập")
                print(f"Step 3: {step3.status.value}")
                
                print("\n✅ Test form hoàn tất!")
            
            elif choice == "5":
                name = input("Tên file screenshot: ").strip() or "screenshot"
                path = tester._take_screenshot(name)
                print(f"📸 Screenshot đã lưu: {path}")
            
            elif choice == "6":
                break
            
            else:
                print("❌ Lựa chọn không hợp lệ!")
    
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        print("💡 Kiểm tra lại URL và kết nối mạng")
    
    finally:
        print("\n🧹 Đang đóng trình duyệt...")
        tester.cleanup()


def run_security_scan():
    """Chạy quét bảo mật"""
    from core.security_scanner import SecurityScanner
    
    print("\n" + "="*60)
    print("🛡️ QUÉT BẢO MẬT")
    print("="*60)
    
    url = input("\n👉 Nhập URL cần quét: ").strip()
    if not url:
        print("❌ URL không được để trống!")
        return
    
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    print(f"\n🔍 Đang quét bảo mật cho: {url}")
    print("⏳ Quá trình này có thể mất vài phút...\n")
    
    scanner = SecurityScanner(url)
    vulnerabilities = scanner.run_full_scan()
    
    print("\n" + "="*60)
    print("📊 KẾT QUẢ QUÉT BẢO MẬT")
    print("="*60)
    
    if not vulnerabilities:
        print("\n✅ Không phát hiện lỗ hổng nào!")
        return
    
    from collections import Counter
    level_counts = Counter(v.level for v in vulnerabilities)
    
    print(f"\n📈 TỔNG QUAN:")
    print(f"   Tổng số lỗ hổng: {len(vulnerabilities)}")
    for level, count in level_counts.items():
        print(f"   {level.value}: {count}")
    
    print(f"\n📋 CHI TIẾT:")
    for i, vuln in enumerate(vulnerabilities, 1):
        print(f"""
   ┌─ Lỗ hổng #{i}
   ├─ Mức độ: {vuln.level.value}
   ├─ Tên: {vuln.name}
   ├─ Mô tả: {vuln.description}
   ├─ Vị trí: {vuln.location}
   ├─ Bằng chứng: {vuln.evidence}
   └─ Khuyến nghị: {vuln.recommendation}
        """)
    
    save = input("\n💾 Lưu báo cáo? (y/n): ").strip().lower()
    if save == 'y':
        import json
        from datetime import datetime
        
        report_file = f"reports/security_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        Path("reports").mkdir(exist_ok=True)
        
        report_data = {
            "scan_time": datetime.now().isoformat(),
            "target_url": url,
            "total_vulnerabilities": len(vulnerabilities),
            "vulnerabilities": [
                {
                    "name": v.name,
                    "level": v.level.value,
                    "description": v.description,
                    "location": v.location,
                    "evidence": v.evidence,
                    "recommendation": v.recommendation,
                    "cwe_id": v.cwe_id
                }
                for v in vulnerabilities
            ]
        }
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Báo cáo đã lưu: {report_file}")


def run_performance_test():
    """Chạy kiểm thử hiệu năng"""
    import time
    import requests
    
    print("\n" + "="*60)
    print("⚡ KIỂM THỬ HIỆU NĂNG")
    print("="*60)
    
    url = input("\n👉 Nhập URL cần test: ").strip()
    if not url:
        print("❌ URL không được để trống!")
        return
    
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    iterations = input("Số lần test (mặc định: 5): ").strip()
    iterations = int(iterations) if iterations.isdigit() else 5
    
    print(f"\n⏳ Đang test hiệu năng ({iterations} lần)...\n")
    
    times = []
    
    for i in range(iterations):
        print(f"  Lần {i+1}/{iterations}...", end=" ")
        start_time = time.time()
        
        try:
            response = requests.get(url, timeout=30)
            elapsed = time.time() - start_time
            
            times.append(elapsed)
            print(f"{elapsed:.2f}s - Status: {response.status_code}")
        except Exception as e:
            print(f"Lỗi: {e}")
    
    if times:
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        
        print("\n" + "="*40)
        print("📊 KẾT QUẢ:")
        print(f"  Thời gian trung bình: {avg_time:.2f}s")
        print(f"  Nhanh nhất: {min_time:.2f}s")
        print(f"  Chậm nhất: {max_time:.2f}s")
        print(f"  Số lần test thành công: {len(times)}/{iterations}")
        
        if avg_time < 1:
            print("\n  ✅ Đánh giá: RẤT TỐT (dưới 1 giây)")
        elif avg_time < 3:
            print("\n  ✅ Đánh giá: TỐT (1-3 giây)")
        elif avg_time < 5:
            print("\n  ⚠️ Đánh giá: TRUNG BÌNH (3-5 giây)")
        else:
            print("\n  ❌ Đánh giá: CHẬM (trên 5 giây) - Cần tối ưu")
    else:
        print("\n❌ Không thể kết nối đến URL!")


def run_sample_tests():
    """Chạy test mẫu có sẵn"""
    import json
    from core.web_tester import WebTester, TestCase, TestStep
    from selenium.webdriver.common.by import By
    
    print("\n" + "="*60)
    print("🧪 CHẠY TEST MẪU")
    print("="*60)
    
    test_file = Path("tests/test_cases.json")
    
    if not test_file.exists():
        print("\n❌ File tests/test_cases.json không tồn tại!")
        print("💡 Tạo file test_cases.json với nội dung test cases")
        return
    
    try:
        with open(test_file, 'r', encoding='utf-8') as f:
            test_data = json.load(f)
        
        print(f"\n📋 Đã load {len(test_data)} test cases")
        
        for i, tc in enumerate(test_data, 1):
            print(f"  {i}. {tc.get('test_name', 'Unnamed')} [{tc.get('priority', 'N/A')}]")
        
        choice = input(f"\n👉 Chọn test case (1-{len(test_data)}, Enter để chạy tất cả): ").strip()
        
        if choice.isdigit() and 1 <= int(choice) <= len(test_data):
            test_cases = [test_data[int(choice) - 1]]
        else:
            test_cases = test_data
        
        print("\n⏳ Đang khởi tạo trình duyệt...")
        tester = WebTester("config.yaml")
        tester.setup_browser()
        
        results = []
        
        for tc in test_cases:
            print(f"\n📝 Test: {tc['test_name']}")
            print("─" * 40)
            
            test_result = TestCase(
                test_id=tc.get('test_id', ''),
                test_name=tc.get('test_name', ''),
                category=tc.get('category', 'General'),
                priority=tc.get('priority', 'MEDIUM')
            )
            
            for step_data in tc.get('steps', []):
                action = step_data.get('action')
                
                if action == 'navigate':
                    tester.navigate_to(step_data.get('url'))
                    print(f"  🌐 Điều hướng: {step_data.get('url')}")
                
                elif action == 'input':
                    by_type = By.ID if step_data.get('by') == 'id' else By.NAME
                    step = tester.input_text(
                        by_type,
                        step_data.get('value'),
                        step_data.get('text', ''),
                        step_data.get('description', '')
                    )
                    test_result.steps.append(step)
                    print(f"  {step.status.value} {step.description}")
                
                elif action == 'click':
                    by_type = By.ID if step_data.get('by') == 'id' else By.CLASS_NAME
                    step = tester.click_element(
                        by_type,
                        step_data.get('value'),
                        step_data.get('description', '')
                    )
                    test_result.steps.append(step)
                    print(f"  {step.status.value} {step.description}")
                
                elif action == 'verify':
                    by_type = By.ID if step_data.get('by') == 'id' else By.CLASS_NAME
                    step = tester.verify_element(
                        by_type,
                        step_data.get('value'),
                        step_data.get('description', '')
                    )
                    test_result.steps.append(step)
                    print(f"  {step.status.value} {step.description}")
                
                elif action == 'wait':
                    import time
                    time.sleep(step_data.get('seconds', 1))
                    print(f"  ⏳ Đợi {step_data.get('seconds', 1)}s")
            
            results.append(test_result)
            
            passed = sum(1 for s in test_result.steps if s.status.value.startswith('✅'))
            total = len(test_result.steps)
            print(f"\n  📊 Kết quả: {passed}/{total} bước thành công")
            print("─" * 40)
        
        print(f"\n{'='*60}")
        print(f"📊 TỔNG KẾT")
        print(f"{'='*60}")
        total_passed = sum(1 for r in results if r.passed_steps == r.total_steps and r.total_steps > 0)
        print(f"  Test cases thành công: {total_passed}/{len(results)}")
        
        save = input("\n💾 Lưu báo cáo? (y/n): ").strip().lower()
        if save == 'y':
            import json
            from datetime import datetime
            
            report_dir = Path("reports")
            report_dir.mkdir(exist_ok=True)
            
            report_file = report_dir / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            report_data = {
                "execution_time": datetime.now().isoformat(),
                "total_test_cases": len(results),
                "passed_test_cases": total_passed,
                "test_cases": [
                    {
                        "test_id": r.test_id,
                        "test_name": r.test_name,
                        "category": r.category,
                        "priority": r.priority,
                        "passed_steps": r.passed_steps,
                        "failed_steps": r.failed_steps,
                        "total_steps": r.total_steps,
                        "status": "PASS" if r.passed_steps == r.total_steps else "FAIL",
                        "steps": [
                            {
                                "action": s.action,
                                "description": s.description,
                                "expected": s.expected,
                                "actual": s.actual,
                                "status": s.status.value,
                                "execution_time": s.execution_time
                            }
                            for s in r.steps
                        ]
                    }
                    for r in results
                ]
            }
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Báo cáo đã lưu: {report_file}")
        
        tester.cleanup()
        
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()


def show_main_menu():
    """Hiển thị menu chính"""
    while True:
        print("\n" + "="*60)
        print("                    📋 MENU CHÍNH")
        print("="*60)
        print("""
    1. 🌐 Kiểm thử Web (Functional Testing)
    2. 🛡️  Quét bảo mật (Security Scanning)
    3. ⚡ Kiểm thử hiệu năng (Performance)
    4. 🧪 Chạy test mẫu
    5. 📖 Xem hướng dẫn sử dụng
    6. 🚪 Thoát
        """)
        print("="*60)
        
        choice = input("👉 Chọn chức năng (1-6): ").strip()
        
        if choice == '1':
            run_functional_test()
        elif choice == '2':
            run_security_scan()
        elif choice == '3':
            run_performance_test()
        elif choice == '4':
            run_sample_tests()
        elif choice == '5':
            show_help()
        elif choice == '6':
            print("\n👋 Cảm ơn bạn đã sử dụng AutoTestPro!")
            print("   Hẹn gặp lại! 🚀\n")
            break
        else:
            print("\n❌ Lựa chọn không hợp lệ! Vui lòng chọn 1-6.")
            input("Nhấn Enter để tiếp tục...")


# ============================================================
# GUI MODE FUNCTIONS
# ============================================================

def run_gui_mode():
    """
    Chạy giao diện đồ họa (GUI Mode)
    Yêu cầu: PyQt6 đã được cài đặt
    """
    try:
        # Kiểm tra PyQt6
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt
        
        logger.info("🎨 Đang khởi động giao diện đồ họa...")
        
        # Cấu hình High DPI
        if hasattr(Qt, 'HighDpiScaleFactorRoundingPolicy'):
            QApplication.setHighDpiScaleFactorRoundingPolicy(
                Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
            )
        
        # Tạo application
        app = QApplication(sys.argv)
        app.setApplicationName("AutoTestPro")
        app.setApplicationDisplayName("AutoTestPro - Professional Testing Tool")
        app.setOrganizationName("AutoTestPro Team")
        app.setApplicationVersion("2.0.0")
        
        # Set style
        app.setStyle("Fusion")
        
        # Import và hiển thị MainWindow
        try:
            from ui.main_window import MainWindow
            window = MainWindow()
            window.show()
            
            logger.info("✅ GUI đã sẵn sàng!")
            
            # Chạy event loop
            sys.exit(app.exec())
            
        except ImportError as e:
            logger.error(f"❌ Không thể import UI modules: {e}")
            print("\n" + "="*60)
            print("⚠️  LỖI KHỞI ĐỘNG GUI!")
            print("="*60)
            print("\nCác file UI chưa được tạo đầy đủ.")
            print("Vui lòng kiểm tra thư mục ui/ có đủ các file:")
            print("  ui/__init__.py")
            print("  ui/main_window.py")
            print("  ui/widgets/__init__.py")
            print("  ui/widgets/dashboard.py")
            print("  ui/widgets/web_tester.py")
            print("  ui/widgets/security.py")
            print("  ui/widgets/performance.py")
            print("  ui/widgets/reports.py")
            print("  ui/styles/__init__.py")
            print("  ui/styles/theme.py")
            print("  ui/styles/icons.py")
            print("\n💡 Hoặc dùng CLI mode:")
            print("   python main.py --cli")
            print("="*60)
            sys.exit(1)
            
    except ImportError as e:
        logger.error(f"❌ PyQt6 chưa được cài đặt: {e}")
        print("\n" + "="*60)
        print("📦 THIẾU THƯ VIỆN GUI!")
        print("="*60)
        print("\nĐể sử dụng giao diện đồ họa, cài đặt:")
        print("   pip install PyQt6 PyQt6-WebEngine")
        print("\n💡 Hoặc dùng CLI mode:")
        print("   python main.py --cli")
        print("="*60)
        
    except Exception as e:
        logger.error(f"❌ Lỗi khởi động GUI: {e}")
        import traceback
        traceback.print_exc()
        print("\n💡 Dùng CLI mode thay thế:")
        print("   python main.py --cli")


def main():
    """
    Hàm main - Entry point của ứng dụng
    
    Cách chạy:
        python main.py              # Tự động chọn mode
        python main.py --cli        # CLI mode
        python main.py --gui        # GUI mode
        python main.py --help       # Hướng dẫn
    """
    # Setup
    setup_logging()
    show_banner()
    
    # Kiểm tra môi trường cơ bản
    if not check_environment():
        sys.exit(1)
    
    # Xử lý command line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if arg in ['--help', '-h', 'help']:
            show_help()
            
        elif arg == '--cli':
            logger.info("📟 Chạy ở chế độ CLI")
            show_main_menu()
            
        elif arg == '--gui':
            # Kiểm tra GUI dependencies
            if check_gui_dependencies():
                logger.info("🖥️ Chạy ở chế độ GUI")
                run_gui_mode()
            else:
                print("\n⚠️ PyQt6 chưa được cài đặt!")
                print("Cài đặt: pip install PyQt6 PyQt6-WebEngine")
                print("Sau đó chạy lại: python main.py --gui")
                print("\n💡 Chuyển sang CLI mode...")
                show_main_menu()
                
        elif arg == '--test-web':
            run_functional_test()
            
        elif arg == '--test-security':
            run_security_scan()
            
        elif arg == '--test-performance':
            run_performance_test()
            
        elif arg == '--test-samples':
            run_sample_tests()
            
        else:
            print(f"❌ Không nhận diện tham số: {arg}")
            print("\nSử dụng:")
            print("  python main.py              # Tự động chọn mode")
            print("  python main.py --cli        # CLI mode")
            print("  python main.py --gui        # GUI mode")
            print("  python main.py --help       # Hướng dẫn")
            print("  python main.py --test-web   # Test web nhanh")
            print("  python main.py --test-security  # Quét bảo mật nhanh")
            print("  python main.py --test-performance  # Test hiệu năng nhanh")
            
    else:
        # Không có tham số -> Tự động chọn mode
        if check_gui_dependencies():
            logger.info("🖥️ Phát hiện PyQt6 - Khởi động GUI mode")
            print("\n💡 Tip: Dùng 'python main.py --cli' để chạy CLI mode")
            run_gui_mode()
        else:
            logger.info("📟 PyQt6 không có sẵn - Chạy CLI mode")
            print("\n💡 Tip: Cài PyQt6 để dùng GUI: pip install PyQt6 PyQt6-WebEngine")
            show_main_menu()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Đã dừng ứng dụng. Tạm biệt!")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"Lỗi không mong muốn: {e}")
        sys.exit(1) 