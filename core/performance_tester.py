# core/performance_tester.py
"""
Module kiểm thử hiệu năng
==========================
"""

import time
import psutil
import threading
from typing import Dict, List, Callable
from dataclasses import dataclass
from datetime import datetime

from loguru import logger


@dataclass
class PerformanceMetrics:
    """Chỉ số hiệu năng"""
    test_name: str
    start_time: datetime
    end_time: datetime
    duration: float
    cpu_percent: float
    memory_mb: float
    custom_metrics: Dict = None


class PerformanceTester:
    """
    Công cụ kiểm thử hiệu năng
    
    Features:
    - CPU monitoring
    - Memory monitoring
    - Response time measurement
    - Load testing
    - Stress testing
    """
    
    def __init__(self):
        self.metrics_history: List[PerformanceMetrics] = []
        logger.info("⚡ Performance Tester initialized")
    
    def measure_execution_time(self, func: Callable, *args, **kwargs) -> float:
        """
        Đo thời gian thực thi của function
        
        Args:
            func: Function cần đo
            *args, **kwargs: Arguments cho function
            
        Returns:
            float: Thời gian thực thi (giây)
        """
        start = time.time()
        func(*args, **kwargs)
        elapsed = time.time() - start
        
        logger.info(f"⏱️ Execution time: {elapsed:.3f}s")
        return elapsed
    
    def monitor_resources(self, duration: int = 60, interval: float = 1.0) -> List[Dict]:
        """
        Monitor CPU và Memory
        
        Args:
            duration: Thời gian monitor (giây)
            interval: Khoảng cách giữa các lần đo (giây)
            
        Returns:
            List[Dict]: Lịch sử measurements
        """
        logger.info(f"📊 Monitoring resources for {duration}s...")
        
        measurements = []
        end_time = time.time() + duration
        
        while time.time() < end_time:
            cpu = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            
            measurements.append({
                "timestamp": datetime.now().isoformat(),
                "cpu_percent": cpu,
                "memory_percent": memory.percent,
                "memory_used_mb": memory.used / (1024 * 1024),
                "memory_available_mb": memory.available / (1024 * 1024)
            })
            
            time.sleep(interval)
        
        # Tính toán thống kê
        if measurements:
            avg_cpu = sum(m["cpu_percent"] for m in measurements) / len(measurements)
            avg_memory = sum(m["memory_percent"] for m in measurements) / len(measurements)
            
            logger.info(f"📊 Average CPU: {avg_cpu:.1f}%")
            logger.info(f"📊 Average Memory: {avg_memory:.1f}%")
        
        return measurements
    
    def stress_test(
        self,
        target_func: Callable,
        num_threads: int = 10,
        num_iterations: int = 100
    ) -> Dict:
        """
        Stress test với multiple threads
        
        Args:
            target_func: Function cần test
            num_threads: Số lượng threads
            num_iterations: Số lần lặp mỗi thread
            
        Returns:
            Dict: Kết quả stress test
        """
        logger.info(f"💪 Stress test: {num_threads} threads x {num_iterations} iterations")
        
        results = []
        errors = []
        lock = threading.Lock()
        
        def worker(thread_id: int):
            for i in range(num_iterations):
                try:
                    start = time.time()
                    target_func()
                    elapsed = time.time() - start
                    
                    with lock:
                        results.append(elapsed)
                except Exception as e:
                    with lock:
                        errors.append({
                            "thread_id": thread_id,
                            "iteration": i,
                            "error": str(e)
                        })
        
        # Tạo và start threads
        threads = []
        start_time = time.time()
        
        for i in range(num_threads):
            t = threading.Thread(target=worker, args=(i,))
            threads.append(t)
            t.start()
        
        # Đợi tất cả threads hoàn thành
        for t in threads:
            t.join()
        
        total_time = time.time() - start_time
        
        # Tính toán thống kê
        summary = {
            "total_time": total_time,
            "total_requests": len(results),
            "errors": len(errors),
            "error_rate": len(errors) / (len(results) + len(errors)) * 100 if (len(results) + len(errors)) > 0 else 0,
            "requests_per_second": len(results) / total_time if total_time > 0 else 0,
            "avg_response_time": sum(results) / len(results) if results else 0,
            "min_response_time": min(results) if results else 0,
            "max_response_time": max(results) if results else 0,
        }
        
        logger.info(f"📊 Stress Test Complete:")
        logger.info(f"  Requests: {summary['total_requests']}")
        logger.info(f"  Errors: {summary['errors']}")
        logger.info(f"  RPS: {summary['requests_per_second']:.2f}")
        logger.info(f"  Avg Time: {summary['avg_response_time']:.3f}s")
        
        return summary