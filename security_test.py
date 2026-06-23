# security_test.py - Quét bảo mật chuyên sâu
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from core.security_scanner import SecurityScanner
import requests
from urllib.parse import urljoin, urlparse
import json
from datetime import datetime

def deep_security_scan():
    """Quét bảo mật chuyên sâu"""
    print("="*70)
    print("🛡️  QUÉT BẢO MẬT CHUYÊN SÂU")
    print("="*70)
    
    url = "https://portfolio-t7a105.vercel.app/"
    print(f"\n🎯 Mục tiêu: {url}")
    print(f"⏰ Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "="*70)
    
    # Khởi tạo scanner
    scanner = SecurityScanner(url)
    all_vulnerabilities = []
    
    # ==========================================
    # TEST 1: Security Headers
    # ==========================================
    print("\n📋 [1/10] KIỂM TRA SECURITY HEADERS")
    print("-"*50)
    
    try:
        response = requests.get(url, timeout=10)
        headers = response.headers
        
        security_headers = {
            "Content-Security-Policy": {
                "description": "Ngăn chặn XSS và code injection",
                "severity": "HIGH",
                "expected": "Phải có để bảo vệ khỏi XSS"
            },
            "X-Content-Type-Options": {
                "description": "Ngăn MIME-type sniffing",
                "severity": "MEDIUM", 
                "expected": "nosniff"
            },
            "X-Frame-Options": {
                "description": "Ngăn clickjacking",
                "severity": "MEDIUM",
                "expected": "DENY hoặc SAMEORIGIN"
            },
            "X-XSS-Protection": {
                "description": "XSS filter của browser",
                "severity": "LOW",
                "expected": "1; mode=block"
            },
            "Strict-Transport-Security": {
                "description": "Bắt buộc dùng HTTPS",
                "severity": "MEDIUM",
                "expected": "max-age=31536000; includeSubDomains"
            },
            "Referrer-Policy": {
                "description": "Kiểm soát thông tin referrer",
                "severity": "LOW",
                "expected": "strict-origin-when-cross-origin"
            },
            "Permissions-Policy": {
                "description": "Giới hạn quyền truy cập API",
                "severity": "LOW",
                "expected": "Phải có"
            }
        }
        
        print("\n   Kết quả kiểm tra headers:")
        print("   " + "-"*40)
        
        missing_headers = []
        for header, info in security_headers.items():
            if header in headers:
                value = headers[header]
                print(f"   ✅ {header}: {value[:60]}...")
            else:
                print(f"   ❌ THIẾU: {header}")
                print(f"      Mô tả: {info['description']}")
                print(f"      Khuyến nghị: {info['expected']}")
                missing_headers.append({
                    "header": header,
                    "description": info['description'],
                    "severity": info['severity'],
                    "recommendation": info['expected']
                })
        
        # Tổng kết headers
        total = len(security_headers)
        present = total - len(missing_headers)
        print(f"\n   📊 Tổng kết: {present}/{total} security headers có mặt")
        
        if missing_headers:
            print(f"   ⚠️ Thiếu {len(missing_headers)} headers bảo mật quan trọng!")
        
    except Exception as e:
        print(f"   ❌ Lỗi kiểm tra headers: {e}")
    
    # ==========================================
    # TEST 2: HTTPS/SSL
    # ==========================================
    print("\n📋 [2/10] KIỂM TRA HTTPS/SSL")
    print("-"*50)
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.url.startswith("https://"):
            print("   ✅ Website dùng HTTPS")
            
            # Kiểm tra redirect HTTP -> HTTPS
            http_url = url.replace("https://", "http://")
            try:
                http_response = requests.get(http_url, timeout=5, allow_redirects=True)
                if http_response.url.startswith("https://"):
                    print("   ✅ HTTP tự động redirect sang HTTPS")
                else:
                    print("   ⚠️ HTTP không redirect sang HTTPS")
            except:
                print("   ℹ️ HTTP không khả dụng (có thể đã chặn)")
        else:
            print("   ❌ Website KHÔNG dùng HTTPS!")
            
    except Exception as e:
        print(f"   ❌ Lỗi: {e}")
    
    # ==========================================
    # TEST 3: Thông tin Server
    # ==========================================
    print("\n📋 [3/10] KIỂM TRA THÔNG TIN SERVER")
    print("-"*50)
    
    try:
        response = requests.get(url, timeout=10)
        
        # Kiểm tra server header
        server = response.headers.get('Server', 'Không tiết lộ')
        print(f"   Server: {server}")
        
        if server != 'Không tiết lộ':
            print("   ⚠️ Server đang tiết lộ thông tin version!")
            print("   💡 Nên ẩn thông tin server để tránh lộ version")
        else:
            print("   ✅ Server không tiết lộ thông tin")
        
        # Kiểm tra powered-by
        powered_by = response.headers.get('X-Powered-By', 'Không tiết lộ')
        print(f"   Powered-By: {powered_by}")
        
        if powered_by != 'Không tiết lộ':
            print("   ⚠️ Đang tiết lộ công nghệ sử dụng!")
        
        # Công nghệ sử dụng
        tech_indicators = {
            'Vercel': 'x-vercel-id' in response.headers or 'x-vercel-cache' in response.headers,
            'Next.js': '__NEXT_DATA__' in response.text if 'text' in str(type(response.text)) else False,
            'React': 'react' in response.text.lower() if 'text' in str(type(response.text)) else False,
        }
        
        print("\n   Công nghệ phát hiện:")
        for tech, detected in tech_indicators.items():
            if detected:
                print(f"   🔍 {tech}: Đã phát hiện")
                
    except Exception as e:
        print(f"   ❌ Lỗi: {e}")
    
    # ==========================================
    # TEST 4: CORS Configuration
    # ==========================================
    print("\n📋 [4/10] KIỂM TRA CORS")
    print("-"*50)
    
    try:
        # Gửi request với Origin khác
        cors_headers = {
            'Origin': 'https://evil-site.com',
            'Access-Control-Request-Method': 'GET'
        }
        
        response = requests.options(url, headers=cors_headers, timeout=10)
        
        allow_origin = response.headers.get('Access-Control-Allow-Origin', '')
        
        if allow_origin == '*':
            print("   ❌ NGUY HIỂM: CORS cho phép tất cả origins (*)")
            print("   💡 Nên giới hạn origins cụ thể")
        elif allow_origin:
            print(f"   ✅ CORS được cấu hình: {allow_origin}")
        else:
            print("   ✅ CORS không cho phép origins không xác định")
            
        # Kiểm tra CORS methods
        allow_methods = response.headers.get('Access-Control-Allow-Methods', '')
        if allow_methods:
            print(f"   Methods allowed: {allow_methods}")
            
    except Exception as e:
        print(f"   ℹ️ Không thể kiểm tra CORS: {e}")
    
    # ==========================================
    # TEST 5: Cookie Security
    # ==========================================
    print("\n📋 [5/10] KIỂM TRA COOKIE")
    print("-"*50)
    
    try:
        response = requests.get(url, timeout=10)
        cookies = response.cookies
        
        if cookies:
            print(f"   Tìm thấy {len(cookies)} cookie(s):")
            for cookie in cookies:
                print(f"\n   🍪 {cookie.name}")
                print(f"      Domain: {cookie.domain}")
                print(f"      Path: {cookie.path}")
                
                # Kiểm tra secure flag
                if hasattr(cookie, 'secure') and cookie.secure:
                    print("      ✅ Secure: Yes")
                else:
                    print("      ⚠️ Secure: No - Cookie có thể bị đánh cắp qua HTTP")
                
                # Kiểm tra httpOnly
                if hasattr(cookie, 'has_nonstandard_attr'):
                    print("      ℹ️ HttpOnly: Cần kiểm tra thủ công")
                
                # Kiểm tra sameSite
                print("      💡 Nên set: SameSite=Strict hoặc Lax")
        else:
            print("   ℹ️ Không có cookies từ server")
            
    except Exception as e:
        print(f"   ❌ Lỗi kiểm tra cookie: {e}")
    
    # ==========================================
    # TEST 6: Information Disclosure
    # ==========================================
    print("\n📋 [6/10] KIỂM TRA LỘ THÔNG TIN")
    print("-"*50)
    
    sensitive_paths = [
        "/.env",
        "/.git/config",
        "/.git/HEAD",
        "/.svn/entries",
        "/wp-config.php",
        "/config.js",
        "/config.json",
        "/backup.zip",
        "/admin",
        "/.DS_Store",
        "/robots.txt",
        "/sitemap.xml",
        "/package.json",
        "/yarn.lock",
        "/package-lock.json",
        "/node_modules/",
        "/src/",
        "/api/",
        "/graphql",
        "/.well-known/security.txt"
    ]
    
    print("   Đang quét các paths nhạy cảm...")
    found_sensitive = []
    
    for path in sensitive_paths:
        try:
            check_url = urljoin(url, path)
            response = requests.get(check_url, timeout=5, allow_redirects=False)
            
            if response.status_code == 200:
                print(f"   ⚠️ PHÁT HIỆN: {path} (HTTP 200)")
                found_sensitive.append({
                    "path": path,
                    "status": response.status_code,
                    "size": len(response.content)
                })
            elif response.status_code in [403]:
                print(f"   🔒 Bị chặn: {path} (HTTP 403) - Tốt!")
            elif response.status_code in [301, 302]:
                print(f"   ↩️ Redirect: {path} (HTTP {response.status_code})")
                
        except Exception:
            pass
    
    if not found_sensitive:
        print("   ✅ Không phát hiện files nhạy cảm bị lộ!")
    
    # ==========================================
    # TEST 7: XSS Protection
    # ==========================================
    print("\n📋 [7/10] KIỂM TRA XSS")
    print("-"*50)
    
    xss_payloads = [
        "<script>alert('XSS')</script>",
        "<img src=x onerror=alert('XSS')>",
        "\"><script>alert('XSS')</script>",
        "javascript:alert('XSS')",
        "<svg onload=alert('XSS')>"
    ]
    
    print("   Đang test XSS...")
    xss_found = []
    
    for payload in xss_payloads:
        try:
            # Test URL parameter injection
            test_url = f"{url}?q={payload}"
            response = requests.get(test_url, timeout=5)
            
            if payload in response.text:
                print(f"   ❌ XSS PHÁT HIỆN: Payload được reflect!")
                print(f"      Payload: {payload}")
                xss_found.append(payload)
            else:
                print(f"   ✅ An toàn với: {payload[:30]}...")
                
        except Exception as e:
            print(f"   ⚠️ Lỗi test: {e}")
    
    if not xss_found:
        print("   ✅ KHÔNG phát hiện lỗ hổng XSS!")
    
    # ==========================================
    # TEST 8: SQL Injection (Basic)
    # ==========================================
    print("\n📋 [8/10] KIỂM TRA SQL INJECTION")
    print("-"*50)
    
    sqli_payloads = [
        "' OR '1'='1",
        "' OR 1=1 --",
        "admin' --",
        "1' AND 1=1 --",
        "' UNION SELECT NULL--"
    ]
    
    print("   Đang test SQL Injection...")
    
    for payload in sqli_payloads:
        try:
            test_url = f"{url}?id={payload}"
            response = requests.get(test_url, timeout=5)
            
            # Tìm dấu hiệu SQL error
            error_indicators = [
                'SQL syntax',
                'mysql_fetch',
                'ORA-',
                'PostgreSQL',
                'SQLite',
                'Unclosed quotation mark',
                'Microsoft OLE DB'
            ]
            
            found_error = False
            for indicator in error_indicators:
                if indicator.lower() in response.text.lower():
                    print(f"   ❌ CÓ THỂ bị SQL Injection!")
                    print(f"      Payload: {payload}")
                    print(f"      Indicator: {indicator}")
                    found_error = True
                    break
            
            if not found_error:
                print(f"   ✅ An toàn với: {payload}")
                
        except Exception as e:
            print(f"   ⚠️ Lỗi test: {e}")
    
    # ==========================================
    # TEST 9: CSRF Protection
    # ==========================================
    print("\n📋 [9/10] KIỂM TRA CSRF")
    print("-"*50)
    
    try:
        from bs4 import BeautifulSoup
        
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        forms = soup.find_all('form')
        
        if forms:
            print(f"   Tìm thấy {len(forms)} form(s):")
            for i, form in enumerate(forms, 1):
                action = form.get('action', '')
                method = form.get('method', 'get').upper()
                
                print(f"\n   Form {i}: {method} {action}")
                
                # Tìm CSRF token
                csrf_inputs = form.find_all('input', {
                    'name': lambda x: x and any(keyword in x.lower() for keyword in ['csrf', 'token', '_token', 'nonce'])
                })
                
                if csrf_inputs:
                    print(f"   ✅ CÓ CSRF protection")
                    for csrf in csrf_inputs:
                        print(f"      Token: {csrf.get('name')}")
                else:
                    if method == 'POST':
                        print(f"   ⚠️ Form POST KHÔNG có CSRF token!")
                    else:
                        print(f"   ℹ️ Form GET (không cần CSRF)")
        else:
            print("   ℹ️ Không tìm thấy forms (web tĩnh/SPA)")
            
    except Exception as e:
        print(f"   ℹ️ Không thể kiểm tra CSRF: {e}")
    
    # ==========================================
    # TEST 10: Rate Limiting
    # ==========================================
    print("\n📋 [10/10] KIỂM TRA RATE LIMITING")
    print("-"*50)
    
    print("   Đang gửi 20 requests liên tiếp...")
    
    import time
    responses = []
    
    for i in range(20):
        try:
            start = time.time()
            response = requests.get(url, timeout=10)
            elapsed = time.time() - start
            
            responses.append({
                "status": response.status_code,
                "time": elapsed
            })
            
        except Exception as e:
            print(f"   ⚠️ Request {i+1} lỗi: {e}")
    
    # Phân tích
    status_429 = sum(1 for r in responses if r['status'] == 429)
    avg_time = sum(r['time'] for r in responses) / len(responses) if responses else 0
    
    print(f"\n   Kết quả:")
    print(f"   • Requests gửi: 20")
    print(f"   • Thành công: {len(responses)}")
    print(f"   • Bị chặn (429): {status_429}")
    print(f"   • Thời gian trung bình: {avg_time:.2f}s")
    
    if status_429 > 0:
        print(f"   ✅ CÓ rate limiting (bảo vệ tốt)")
    else:
        print(f"   ⚠️ KHÔNG có rate limiting rõ ràng")
    
    # ==========================================
    # TỔNG KẾT
    # ==========================================
    print("\n" + "="*70)
    print("📊 TỔNG KẾT BẢO MẬT")
    print("="*70)
    
    print(f"""
🎯 URL: {url}
⏰ Thời gian quét: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📈 KẾT QUẢ:
   • Security Headers: {present}/{total} hiện diện
   • HTTPS: {'✅ Đã bật' if url.startswith('https://') else '❌ Chưa bật'}
   • XSS Vulnerabilities: {len(xss_found)} phát hiện
   • Sensitive Files: {len(found_sensitive)} bị lộ
   • Rate Limiting: {'✅ Có' if status_429 > 0 else '⚠️ Không rõ ràng'}

🛡️ ĐÁNH GIÁ CHUNG:
    """)
    
    # Tính điểm bảo mật
    security_score = 10
    
    if missing_headers:
        security_score -= len(missing_headers) * 0.5
    if not url.startswith('https://'):
        security_score -= 3
    if xss_found:
        security_score -= len(xss_found) * 2
    if found_sensitive:
        security_score -= len(found_sensitive) * 2
    if status_429 == 0:
        security_score -= 0.5
    
    security_score = max(0, min(10, security_score))
    
    if security_score >= 9:
        print("   🌟 XUẤT SẮC - Bảo mật rất tốt!")
    elif security_score >= 7:
        print("   ✅ TỐT - Cần cải thiện một số điểm")
    elif security_score >= 5:
        print("   ⚠️ TRUNG BÌNH - Cần tăng cường bảo mật")
    else:
        print("   🔴 KÉM - Cần khắc phục ngay!")
    
    print(f"   Điểm bảo mật: {security_score}/10")
    
    # Khuyến nghị
    print("\n💡 KHUYẾN NGHỊ BẢO MẬT:")
    print("-"*40)
    
    recommendations = []
    
    if missing_headers:
        recommendations.append("🔴 Thêm các security headers còn thiếu (CSP, HSTS, X-Frame-Options)")
    if not url.startswith('https://'):
        recommendations.append("🔴 Bắt buộc sử dụng HTTPS")
    if xss_found:
        recommendations.append("🔴 Fix lỗ hổng XSS - Validate và encode input")
    if found_sensitive:
        recommendations.append("🟡 Ẩn các files nhạy cảm (.env, .git, config...)")
    if status_429 == 0:
        recommendations.append("🟡 Thêm rate limiting để chống DDoS")
    
    recommendations.extend([
        "🟢 Bật CSP (Content-Security-Policy) để chống XSS",
        "🟢 Thêm HSTS để bắt buộc HTTPS",
        "🟢 Cấu hình CORS chặt chẽ hơn",
        "🟢 Thêm security.txt vào /.well-known/security.txt",
        "🟢 Định kỳ quét bảo mật tự động"
    ])
    
    for rec in recommendations:
        print(f"   {rec}")
    
    # Lưu báo cáo
    report = {
        "scan_time": datetime.now().isoformat(),
        "url": url,
        "security_score": security_score,
        "headers": {
            "present": present,
            "missing": len(missing_headers),
            "missing_list": missing_headers
        },
        "https": url.startswith('https://'),
        "xss_found": len(xss_found),
        "sensitive_files": found_sensitive,
        "rate_limiting": status_429 > 0,
        "recommendations": recommendations
    }
    
    report_file = f"reports/security_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    Path("reports").mkdir(exist_ok=True)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n📁 Báo cáo đã lưu: {report_file}")
    print("\n✅ QUÉT BẢO MẬT HOÀN TẤT!")

if __name__ == "__main__":
    deep_security_scan()