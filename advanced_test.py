# advanced_test.py - Test nâng cao portfolio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from core.web_tester import WebTester
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

def advanced_portfolio_test():
    """Test nâng cao cho portfolio website"""
    print("="*60)
    print("🚀 TEST NÂNG CAO PORTFOLIO")
    print("="*60)
    
    tester = WebTester("config.yaml")
    
    try:
        # Khởi tạo browser
        tester.setup_browser()
        url = "https://portfolio-t7a105.vercel.app/"
        tester.navigate_to(url)
        time.sleep(3)
        
        # ==========================================
        # TEST 1: Tìm tất cả text trong trang
        # ==========================================
        print("\n📝 TEST 1: NỘI DUNG TRANG WEB")
        print("-"*40)
        try:
            body_text = tester.driver.find_element(By.TAG_NAME, "body").text
            # Lấy 200 ký tự đầu tiên
            preview = body_text[:200].replace('\n', ' ').strip()
            print(f"✅ Nội dung tìm thấy: {preview}...")
            print(f"   Tổng số ký tự: {len(body_text)}")
        except Exception as e:
            print(f"❌ Không đọc được nội dung: {e}")
        
        # ==========================================
        # TEST 2: Kiểm tra tất cả headings
        # ==========================================
        print("\n📑 TEST 2: KIỂM TRA HEADINGS")
        print("-"*40)
        for level in range(1, 7):
            headings = tester.driver.find_elements(By.TAG_NAME, f"h{level}")
            if headings:
                print(f"✅ H{level}: {len(headings)} heading(s)")
                for h in headings[:3]:  # In tối đa 3
                    print(f"   • {h.text.strip()}")
        
        # ==========================================
        # TEST 3: Kiểm tra tất cả links
        # ==========================================
        print("\n🔗 TEST 3: KIỂM TRA LINKS")
        print("-"*40)
        links = tester.driver.find_elements(By.TAG_NAME, "a")
        working_links = 0
        broken_links = 0
        
        for link in links[:10]:  # Kiểm tra 10 links đầu
            href = link.get_attribute("href")
            text = link.text.strip() or "[Không có text]"
            if href:
                if href.startswith(('http://', 'https://', '/')):
                    working_links += 1
                    print(f"✅ {text[:50]}")
                    print(f"   -> {href[:80]}")
                else:
                    broken_links += 1
                    print(f"⚠️ {text[:50]}: {href}")
        
        print(f"\n   Tổng kết: {working_links} links hợp lệ, {broken_links} links không hợp lệ")
        
        # ==========================================
        # TEST 4: Kiểm tra hình ảnh
        # ==========================================
        print("\n🖼️ TEST 4: KIỂM TRA HÌNH ẢNH")
        print("-"*40)
        images = tester.driver.find_elements(By.TAG_NAME, "img")
        images_with_alt = 0
        images_without_alt = 0
        
        for img in images[:10]:
            src = img.get_attribute("src")
            alt = img.get_attribute("alt")
            
            if alt:
                images_with_alt += 1
                print(f"✅ Alt: '{alt[:50]}'")
            else:
                images_without_alt += 1
                print(f"⚠️ Thiếu alt text: {src[:80]}")
        
        print(f"\n   Tổng kết: {images_with_alt} có alt, {images_without_alt} thiếu alt")
        
        # ==========================================
        # TEST 5: Kiểm tra meta tags SEO
        # ==========================================
        print("\n🔍 TEST 5: KIỂM TRA SEO")
        print("-"*40)
        
        # Title
        title = tester.driver.title
        print(f"{'✅' if title else '❌'} Title: {title}")
        
        # Meta description
        try:
            meta_desc = tester.driver.find_element(
                By.CSS_SELECTOR, 'meta[name="description"]'
            ).get_attribute("content")
            print(f"✅ Meta Description: {meta_desc[:100]}")
        except:
            print("❌ Thiếu Meta Description")
        
        # Meta keywords
        try:
            meta_keywords = tester.driver.find_element(
                By.CSS_SELECTOR, 'meta[name="keywords"]'
            ).get_attribute("content")
            print(f"✅ Meta Keywords: {meta_keywords[:100]}")
        except:
            print("⚠️ Không có Meta Keywords")
        
        # Open Graph tags
        og_tags = tester.driver.find_elements(
            By.CSS_SELECTOR, 'meta[property^="og:"]'
        )
        print(f"{'✅' if og_tags else '⚠️'} Open Graph tags: {len(og_tags)} tags")
        
        # ==========================================
        # TEST 6: Kiểm tra responsive
        # ==========================================
        print("\n📱 TEST 6: RESPONSIVE DESIGN")
        print("-"*40)
        
        devices = {
            "Desktop Full HD": (1920, 1080),
            "Desktop HD": (1366, 768),
            "Tablet ngang": (1024, 768),
            "Tablet dọc": (768, 1024),
            "Mobile lớn": (414, 896),
            "Mobile nhỏ": (375, 667),
        }
        
        for device, (width, height) in devices.items():
            tester.driver.set_window_size(width, height)
            time.sleep(1)
            
            # Kiểm tra các vấn đề responsive
            has_horizontal_scroll = tester.driver.execute_script(
                "return document.documentElement.scrollWidth > document.documentElement.clientWidth;"
            )
            
            # Kiểm tra viewport
            viewport_width = tester.driver.execute_script(
                "return window.innerWidth;"
            )
            
            status = "❌" if has_horizontal_scroll else "✅"
            print(f"{status} {device} ({width}x{height})")
            
            # Chụp screenshot cho mỗi thiết bị
            tester._take_screenshot(f"responsive_{device.replace(' ', '_').lower()}")
        
        # Reset về desktop
        tester.driver.set_window_size(1920, 1080)
        
        # ==========================================
        # TEST 7: Kiểm tra performance
        # ==========================================
        print("\n⚡ TEST 7: HIỆU NĂNG")
        print("-"*40)
        
        # Lấy performance metrics
        metrics = tester.driver.execute_script("""
            var performance = window.performance;
            var timing = performance.timing;
            return {
                pageLoadTime: timing.loadEventEnd - timing.navigationStart,
                domReady: timing.domContentLoadedEventEnd - timing.navigationStart,
                redirect: timing.redirectEnd - timing.redirectStart,
                dns: timing.domainLookupEnd - timing.domainLookupStart,
                connect: timing.connectEnd - timing.connectStart,
                request: timing.responseStart - timing.requestStart,
                response: timing.responseEnd - timing.responseStart,
                domComplete: timing.domComplete - timing.domLoading
            };
        """)
        
        if metrics:
            print(f"   Page Load: {metrics.get('pageLoadTime', 0)}ms")
            print(f"   DOM Ready: {metrics.get('domReady', 0)}ms")
            print(f"   DNS Lookup: {metrics.get('dns', 0)}ms")
            print(f"   Connection: {metrics.get('connect', 0)}ms")
            print(f"   Request: {metrics.get('request', 0)}ms")
            print(f"   Response: {metrics.get('response', 0)}ms")
            
            # Đánh giá
            load_time = metrics.get('pageLoadTime', 0)
            if load_time < 1000:
                print(f"   ✅ Đánh giá: RẤT NHANH (< 1s)")
            elif load_time < 3000:
                print(f"   ✅ Đánh giá: TỐT (1-3s)")
            elif load_time < 5000:
                print(f"   ⚠️ Đánh giá: TRUNG BÌNH (3-5s)")
            else:
                print(f"   ❌ Đánh giá: CHẬM (> 5s)")
        
        # ==========================================
        # TEST 8: Screenshot đầy đủ
        # ==========================================
        print("\n📸 TEST 8: CHỤP MÀN HÌNH")
        print("-"*40)
        
        # Screenshot toàn trang
        original_size = tester.driver.get_window_size()
        
        # Lấy chiều cao thực của trang
        total_height = tester.driver.execute_script(
            "return Math.max( document.body.scrollHeight, "
            "document.body.offsetHeight, "
            "document.documentElement.clientHeight, "
            "document.documentElement.scrollHeight, "
            "document.documentElement.offsetHeight );"
        )
        
        # Set window size để chụp toàn trang
        tester.driver.set_window_size(1920, total_height)
        time.sleep(2)
        
        tester._take_screenshot("fullpage_screenshot")
        print("✅ Đã chụp fullpage screenshot")
        
        # Reset window size
        tester.driver.set_window_size(
            original_size['width'], 
            original_size['height']
        )
        
        # ==========================================
        # TỔNG KẾT
        # ==========================================
        print("\n" + "="*60)
        print("✅ KIỂM THỬ HOÀN TẤT!")
        print("="*60)
        print(f"""
📊 TỔNG KẾT:
  • Số lượng links: {len(links)}
  • Số lượng images: {len(images)}
  • Images có alt text: {images_with_alt}/{len(images)}
  • Thời gian tải trang: {load_time}ms
  
📁 Screenshots được lưu trong thư mục: screenshots/
  • fullpage_screenshot_*.png
  • responsive_*.png
  
💡 GỢI Ý CẢI THIỆN:
  1. Thêm alt text cho {images_without_alt} ảnh thiếu
  2. Tối ưu thời gian tải nếu > 3s
  3. Đảm bảo responsive trên tất cả thiết bị
  4. Thêm meta description cho SEO
        """)
        
    except Exception as e:
        print(f"\n❌ LỖI: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print(f"\n🧹 Đang đóng trình duyệt...")
        tester.cleanup()
        print("👋 Hoàn tất!")

if __name__ == "__main__":
    advanced_portfolio_test()