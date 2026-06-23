# fix_browser.py - Sửa lỗi ChromeDriver cho Chrome 149
print("="*60)
print("🔧 ĐANG SỬA LỖI CHROMEDRIVER")
print("="*60)

import os
import sys

# Bước 1: Xóa cache webdriver-manager cũ
print("\n1. Xóa cache cũ...")
cache_paths = [
    os.path.expanduser("~/.wdm"),
    os.path.join(os.environ.get('LOCALAPPDATA', ''), '.wdm'),
    os.path.join(os.environ.get('USERPROFILE', ''), '.wdm'),
]

for path in cache_paths:
    if os.path.exists(path):
        print(f"   Đã xóa: {path}")
        import shutil
        shutil.rmtree(path, ignore_errors=True)

print("   ✅ Cache đã được xóa")

# Bước 2: Cài đặt lại webdriver-manager
print("\n2. Cài đặt lại webdriver-manager...")
os.system(f"{sys.executable} -m pip install --upgrade webdriver-manager --no-cache-dir")

# Bước 3: Test cài đặt
print("\n3. Kiểm tra cài đặt...")
try:
    from webdriver_manager.chrome import ChromeDriverManager
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    
    print("   ✅ Import thành công")
    
    # Test download driver
    print("\n4. Tải ChromeDriver phù hợp...")
    driver_path = ChromeDriverManager().install()
    print(f"   ✅ Driver path: {driver_path}")
    
    # Test mở browser
    print("\n5. Test mở Chrome...")
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(driver_path)
    driver = webdriver.Chrome(service=service, options=options)
    
    print("   ✅ Chrome đã mở thành công!")
    
    # Test mở trang web
    print("\n6. Test mở website...")
    driver.get("https://www.google.com")
    print(f"   ✅ Title: {driver.title}")
    
    # Đóng browser
    driver.quit()
    
    print("\n" + "="*60)
    print("✅ TẤT CẢ HOẠT ĐỘNG TỐT!")
    print("="*60)
    print("\nBây giờ bạn có thể chạy: python main.py")
    
except Exception as e:
    print(f"\n❌ LỖI: {e}")
    print("\n🔧 Thử giải pháp khác:")
    print("1. Tải ChromeDriver thủ công từ:")
    print("   https://googlechromelabs.github.io/chrome-for-testing/")
    print(f"   Tìm phiên bản cho Chrome 149")
    print("2. Hoặc đổi sang Firefox:")
    print("   Sửa config.yaml: browser: 'firefox'")