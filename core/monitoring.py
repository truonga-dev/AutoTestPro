# core/monitoring.py
"""
Real-time Website Monitoring System
Giám sát uptime, response time, SSL, và cảnh báo
"""

import time
import threading
import requests
import ssl
import socket
from datetime import datetime, timedelta
from collections import deque
from pathlib import Path
import json
from loguru import logger


class WebsiteMonitor:
    """Monitor website real-time"""
    
    def __init__(self, url, check_interval=60, alert_threshold=5.0):
        self.url = url
        self.check_interval = check_interval
        self.alert_threshold = alert_threshold
        self.history = deque(maxlen=10000)
        self.alerts = deque(maxlen=1000)
        self.is_running = False
        self.monitor_thread = None
        self.callbacks = []
        self.hostname = self._get_hostname()
    
    def _get_hostname(self):
        from urllib.parse import urlparse
        return urlparse(self.url).hostname
    
    def on_alert(self, callback):
        """Đăng ký callback khi có cảnh báo"""
        self.callbacks.append(callback)
    
    def start(self):
        """Bắt đầu monitor"""
        if self.is_running:
            return
        
        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info(f"📡 Started monitoring: {self.url}")
    
    def stop(self):
        """Dừng monitor"""
        self.is_running = False
        logger.info("📡 Monitoring stopped")
    
    def _monitor_loop(self):
        """Vòng lặp monitor chính"""
        while self.is_running:
            try:
                result = self._check_once()
                self.history.append(result)
                
                # Kiểm tra alerts
                self._check_alerts(result)
                
            except Exception as e:
                logger.error(f"Monitor error: {e}")
            
            time.sleep(self.check_interval)
    
    def _check_once(self):
        """Thực hiện một lần check"""
        start_time = time.time()
        result = {
            'timestamp': datetime.now().isoformat(),
            'url': self.url,
            'status': None,
            'response_time': None,
            'size': 0,
            'ssl_valid': None,
            'ssl_days_left': None,
            'error': None
        }
        
        try:
            # HTTP Check
            response = requests.get(
                self.url,
                timeout=30,
                headers={'User-Agent': 'AutoTestPro Monitor/3.0'},
                allow_redirects=True
            )
            
            result['status'] = response.status_code
            result['response_time'] = time.time() - start_time
            result['size'] = len(response.content)
            result['final_url'] = response.url
            
            # SSL Check (nếu HTTPS)
            if self.url.startswith('https://'):
                ssl_info = self._check_ssl()
                result['ssl_valid'] = ssl_info['valid']
                result['ssl_days_left'] = ssl_info['days_left']
                result['ssl_issuer'] = ssl_info.get('issuer', '')
            
        except requests.exceptions.Timeout:
            result['error'] = 'Timeout'
            result['response_time'] = 30.0
        except requests.exceptions.ConnectionError:
            result['error'] = 'Connection Failed'
        except Exception as e:
            result['error'] = str(e)[:100]
        
        return result
    
    def _check_ssl(self):
        """Kiểm tra SSL certificate"""
        try:
            context = ssl.create_default_context()
            with socket.create_connection((self.hostname, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=self.hostname) as ssock:
                    cert = ssock.getpeercert()
                    
                    expire_date = datetime.strptime(
                        cert['notAfter'], '%b %d %H:%M:%S %Y %Z'
                    )
                    days_left = (expire_date - datetime.now()).days
                    
                    return {
                        'valid': True,
                        'days_left': days_left,
                        'expired': days_left <= 0,
                        'expiring_soon': 0 < days_left <= 30,
                        'issuer': dict(x[0] for x in cert.get('issuer', [])),
                        'subject': dict(x[0] for x in cert.get('subject', []))
                    }
        except Exception as e:
            return {'valid': False, 'days_left': 0, 'error': str(e)}
    
    def _check_alerts(self, result):
        """Kiểm tra và tạo alerts"""
        alert = None
        
        # Status code alerts
        if result['status'] is None:
            alert = {
                'type': 'CRITICAL',
                'message': f"Website DOWN: {self.url}",
                'detail': result.get('error', 'Unknown error'),
                'timestamp': result['timestamp']
            }
        elif result['status'] >= 500:
            alert = {
                'type': 'CRITICAL',
                'message': f"Server Error: {result['status']}",
                'detail': f"Response time: {result['response_time']:.2f}s",
                'timestamp': result['timestamp']
            }
        elif result['status'] >= 400:
            alert = {
                'type': 'WARNING',
                'message': f"Client Error: {result['status']}",
                'detail': f"Response time: {result['response_time']:.2f}s",
                'timestamp': result['timestamp']
            }
        
        # Response time alerts
        if result['response_time'] and result['response_time'] > self.alert_threshold:
            alert = {
                'type': 'WARNING',
                'message': f"Slow Response: {result['response_time']:.2f}s",
                'detail': f"Threshold: {self.alert_threshold}s",
                'timestamp': result['timestamp']
            }
        
        # SSL alerts
        if result.get('ssl_expiring_soon'):
            alert = {
                'type': 'WARNING',
                'message': f"SSL Expiring Soon: {result['ssl_days_left']} days left",
                'detail': 'Renew SSL certificate',
                'timestamp': result['timestamp']
            }
        elif result.get('ssl_expired'):
            alert = {
                'type': 'CRITICAL',
                'message': 'SSL Certificate EXPIRED!',
                'detail': 'Renew immediately',
                'timestamp': result['timestamp']
            }
        
        if alert:
            self.alerts.append(alert)
            # Gọi callbacks
            for cb in self.callbacks:
                try:
                    cb(alert)
                except:
                    pass
    
    def get_uptime_percentage(self, hours=24):
        """Tính % uptime trong khoảng thời gian"""
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = [
            h for h in self.history
            if datetime.fromisoformat(h['timestamp']) > cutoff
        ]
        
        if not recent:
            return 100.0
        
        successful = sum(
            1 for h in recent
            if h['status'] and h['status'] < 400
        )
        return (successful / len(recent)) * 100
    
    def get_avg_response_time(self, hours=24):
        """Tính thời gian phản hồi trung bình"""
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = [
            h for h in self.history
            if datetime.fromisoformat(h['timestamp']) > cutoff
            and h['response_time'] is not None
        ]
        
        if not recent:
            return 0
        
        return sum(h['response_time'] for h in recent) / len(recent)
    
    def get_stats(self):
        """Lấy thống kê tổng hợp"""
        return {
            'url': self.url,
            'total_checks': len(self.history),
            'uptime_24h': self.get_uptime_percentage(24),
            'uptime_7d': self.get_uptime_percentage(168),
            'avg_response_24h': self.get_avg_response_time(24),
            'total_alerts': len(self.alerts),
            'is_monitoring': self.is_running,
            'last_check': self.history[-1] if self.history else None
        }
    
    def get_recent_history(self, count=50):
        """Lấy lịch sử gần đây"""
        return list(self.history)[-count:]
    
    def get_recent_alerts(self, count=20):
        """Lấy alerts gần đây"""
        return list(self.alerts)[-count:]
    
    def save_report(self, output_dir="reports"):
        """Lưu báo cáo monitor"""
        Path(output_dir).mkdir(exist_ok=True)
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'stats': self.get_stats(),
            'recent_history': list(self.history)[-1000:],
            'recent_alerts': list(self.alerts)[-100:]
        }
        
        filename = f"monitor_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = Path(output_dir) / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
        
        return str(filepath)


class MonitorManager:
    """Quản lý nhiều monitors cùng lúc"""
    
    def __init__(self):
        self.monitors = {}
    
    def add_monitor(self, name, url, check_interval=60):
        """Thêm một monitor mới"""
        if name in self.monitors:
            self.monitors[name].stop()
        
        monitor = WebsiteMonitor(url, check_interval)
        self.monitors[name] = monitor
        monitor.start()
        
        logger.info(f"✅ Added monitor: {name} -> {url}")
        return monitor
    
    def remove_monitor(self, name):
        """Xóa monitor"""
        if name in self.monitors:
            self.monitors[name].stop()
            del self.monitors[name]
            logger.info(f"🗑 Removed monitor: {name}")
    
    def stop_all(self):
        """Dừng tất cả monitors"""
        for monitor in self.monitors.values():
            monitor.stop()
        logger.info("📡 All monitors stopped")
    
    def get_all_stats(self):
        """Lấy thống kê từ tất cả monitors"""
        return {
            name: monitor.get_stats()
            for name, monitor in self.monitors.items()
        }