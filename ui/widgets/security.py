# ui/widgets/security.py
"""Widget quét bảo mật chuyên nghiệp - Tích hợp SQLMap + ZAP"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from ..styles.theme import AppTheme
from ..styles.icons import AppIcons
import json, os, threading
from datetime import datetime
from pathlib import Path
from collections import Counter


class SecurityGauge(QWidget):
    """Đồng hồ đo điểm bảo mật"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.value = 0
        self.setMinimumSize(160, 160)
        self.setMaximumSize(200, 200)
    
    def setValue(self, value):
        self.value = max(0, min(100, value))
        self.update()
    
    def paintEvent(self, event):
        from PyQt6.QtCore import QRect
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w, h = self.width(), self.height()
        size = min(w, h) - 20
        x, y = (w - size) / 2, (h - size) / 2
        
        # Background arc
        pen = QPen(QColor(AppTheme.BG_LIGHT), 14)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(int(x), int(y), int(size), int(size), 135 * 16, 270 * 16)
        
        # Value arc
        angle = int(270 * self.value / 100 * 16)
        
        if self.value >= 80:
            color = QColor(AppTheme.SUCCESS)
        elif self.value >= 50:
            color = QColor(AppTheme.WARNING)
        else:
            color = QColor(AppTheme.ERROR)
        
        gradient = QLinearGradient(0, 0, w, h)
        gradient.setColorAt(0, color)
        gradient.setColorAt(1, color.lighter(150))
        
        pen = QPen(QBrush(gradient), 14)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(int(x), int(y), int(size), int(size), 135 * 16, -angle)
        
        # Center text
        painter.setPen(QColor(AppTheme.TEXT_PRIMARY))
        font = QFont("Segoe UI", int(size / 4), QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRect(0, 0, int(w), int(h)), Qt.AlignmentFlag.AlignCenter, f"{self.value}%")
        
        # Subtitle
        font_small = QFont("Segoe UI", int(size / 8))
        painter.setFont(font_small)
        painter.setPen(QColor(AppTheme.TEXT_SECONDARY))
        
        if self.value >= 80:
            rating = "Bảo mật tốt"
        elif self.value >= 50:
            rating = "Cần cải thiện"
        else:
            rating = "Nguy cơ cao"
        
        painter.drawText(int(w/2 - 50), int(h/2 + size/6), 100, 20, Qt.AlignmentFlag.AlignCenter, rating)
        painter.end()


class SeverityBadge(QFrame):
    """Badge hiển thị số lượng theo mức độ"""
    
    def __init__(self, label, color, parent=None):
        super().__init__(parent)
        self.color = color
        self.setStyleSheet(f"""
            QFrame {{
                background: {AppTheme.BG_CARD};
                border-radius: 10px;
                border-left: 4px solid {color};
                padding: 10px 14px;
            }}
        """)
        
        layout = QHBoxLayout()
        layout.setSpacing(10)
        
        self.count_lbl = QLabel("0")
        self.count_lbl.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        self.count_lbl.setStyleSheet(f"color: {color};")
        layout.addWidget(self.count_lbl)
        
        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        
        label_lbl = QLabel(label)
        label_lbl.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-size: 10px; font-weight: 600; text-transform: uppercase;")
        text_col.addWidget(label_lbl)
        
        layout.addLayout(text_col)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def set_count(self, count):
        self.count_lbl.setText(str(count))


class SecurityScanWorker(QThread):
    """Worker quét bảo mật nâng cao"""
    progress = pyqtSignal(int)
    result = pyqtSignal(dict)
    log = pyqtSignal(str)
    finished = pyqtSignal(dict)
    
    def __init__(self, url, use_sqlmap=False, use_zap=False):
        super().__init__()
        self.url = url
        self.use_sqlmap = use_sqlmap
        self.use_zap = use_zap
    
    def run(self):
        try:
            from core.advanced_security import AdvancedSecurityScanner
            
            self.log.emit(f"🛡️ Bắt đầu quét bảo mật nâng cao: {self.url}")
            self.log.emit(f"⏰ {datetime.now().strftime('%H:%M:%S')}")
            self.log.emit("=" * 60)
            
            scanner = AdvancedSecurityScanner(self.url)
            results = scanner.run_full_scan(
                use_sqlmap=self.use_sqlmap,
                use_zap=self.use_zap
            )
            
            # Gửi kết quả
            self.progress.emit(10)
            
            # Headers
            headers = results.get("headers", {})
            missing = headers.get("missing", [])
            for h in missing:
                self.log.emit(f"  ❌ Thiếu header: {h['header']}")
                self.result.emit({
                    "name": f"Missing {h['header']}",
                    "level": "🟡 MEDIUM",
                    "location": self.url,
                    "recommendation": h.get("recommendation", ""),
                    "cwe_id": ""
                })
            for h_name, h_info in headers.get("present", {}).items():
                self.log.emit(f"  ✅ {h_name}: {h_info['value'][:50]}...")
            
            self.progress.emit(25)
            
            # SSL/TLS
            ssl = results.get("ssl", {})
            if ssl.get("valid"):
                self.log.emit(f"  ✅ SSL Valid, expires in {ssl.get('days_left', '?')} days")
            else:
                self.log.emit(f"  ❌ SSL Issue: {ssl.get('error', 'Unknown')}")
            
            self.progress.emit(40)
            
            # CORS
            cors = results.get("cors", [])
            for c in cors:
                self.log.emit(f"  ❌ CORS Issue: {c['detail']}")
                self.result.emit({
                    "name": "CORS Misconfiguration",
                    "level": "🔴 CRITICAL" if c.get("severity") == "CRITICAL" else "🟠 HIGH",
                    "location": c.get("origin", ""),
                    "recommendation": "Cấu hình CORS chặt chẽ, chỉ cho phép origins tin cậy",
                    "cwe_id": "CWE-942"
                })
            
            self.progress.emit(55)
            
            # Information Disclosure
            disclosures = results.get("info_disclosure", [])
            for d in disclosures:
                self.log.emit(f"  ❌ Lộ thông tin: {d['path']}")
                self.result.emit({
                    "name": f"Information Disclosure: {d['path']}",
                    "level": "🟠 HIGH" if d.get("severity") == "HIGH" else "🟡 MEDIUM",
                    "location": d['path'],
                    "recommendation": "Ẩn hoặc chặn truy cập file nhạy cảm",
                    "cwe_id": "CWE-200"
                })
            
            self.progress.emit(70)
            
            # XSS
            xss = results.get("xss", [])
            for x in xss:
                self.log.emit(f"  ❌ XSS: {x['parameter']}")
                self.result.emit({
                    "name": f"Reflected XSS in {x['parameter']}",
                    "level": "🟠 HIGH",
                    "location": x['url'],
                    "recommendation": "Validate và encode tất cả user input",
                    "cwe_id": "CWE-79"
                })
            
            self.progress.emit(85)
            
            # Open Ports
            ports = results.get("open_ports", [])
            for p in ports:
                self.log.emit(f"  ⚠️ Open port: {p['port']} ({p['service']})")
                self.result.emit({
                    "name": f"Open Port: {p['port']} ({p['service']})",
                    "level": "🟠 HIGH" if p.get("severity") == "HIGH" else "🟡 MEDIUM",
                    "location": f"{scanner.hostname}:{p['port']}",
                    "recommendation": f"Đóng port {p['port']} nếu không cần thiết",
                    "cwe_id": ""
                })
            
            self.progress.emit(95)
            
            # Score
            score = results.get("score", 0)
            summary = results.get("summary", {})
            
            self.log.emit("=" * 60)
            self.log.emit(f"✅ Quét hoàn tất!")
            self.log.emit(f"📊 Tổng issues: {summary.get('total_issues', 0)}")
            self.log.emit(f"🔴 Critical: {summary.get('critical', 0)}")
            self.log.emit(f"🟠 High: {summary.get('high', 0)}")
            self.log.emit(f"🟡 Medium: {summary.get('medium', 0)}")
            self.log.emit(f"🛡️ Điểm bảo mật: {score}/100")
            
            # Lưu báo cáo
            scanner.save_report(results)
            
            self.progress.emit(100)
            
            final_summary = {
                "score": score,
                "critical": summary.get("critical", 0),
                "high": summary.get("high", 0),
                "medium": summary.get("medium", 0),
                "low": summary.get("low", 0),
                "total": summary.get("total_issues", 0),
                "recommendations": summary.get("top_recommendations", [])
            }
            
            self.finished.emit(final_summary)
            
        except Exception as e:
            self.log.emit(f"❌ Lỗi: {e}")
            import traceback
            self.log.emit(traceback.format_exc())
            self.finished.emit({"score": 0, "critical": 0, "high": 0, "medium": 0, "low": 0, "total": 0, "recommendations": [str(e)]})


class SecurityWidget(QWidget):
    """Widget bảo mật chuyên nghiệp - Tích hợp Advanced + SQLMap + ZAP"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.worker = None
        self.scan_results = []
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Header
        header = QHBoxLayout()
        
        title_section = QVBoxLayout()
        title = QLabel('🛡️ Advanced Security Scanner')
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AppTheme.ERROR};")
        title_section.addWidget(title)
        
        subtitle = QLabel('Tích hợp SQLMap + OWASP ZAP + Advanced Checks')
        subtitle.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; font-size: 11px;")
        title_section.addWidget(subtitle)
        
        header.addLayout(title_section)
        header.addStretch()
        
        # Quick buttons
        self.btn_export = QPushButton('↗ Xuất báo cáo')
        self.btn_export.setObjectName('outlineBtn')
        self.btn_export.clicked.connect(self.export_report)
        self.btn_export.setEnabled(False)
        header.addWidget(self.btn_export)
        
        self.btn_clear = QPushButton('🗑 Xóa')
        self.btn_clear.setObjectName('dangerBtn')
        self.btn_clear.clicked.connect(self.clear_results)
        header.addWidget(self.btn_clear)
        
        layout.addLayout(header)
        
        # URL Input
        url_group = QGroupBox('🎯 Target URL')
        url_layout = QHBoxLayout()
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.setText("https://portfolio-t7a105.vercel.app/")
        self.url_input.returnPressed.connect(self.start_scan)
        url_layout.addWidget(self.url_input, 1)
        
        # Options
        url_layout.addWidget(QLabel('Tools:'))
        self.chk_sqlmap = QCheckBox('SQLMap')
        self.chk_sqlmap.setToolTip('Quét SQL Injection chuyên sâu với SQLMap')
        url_layout.addWidget(self.chk_sqlmap)
        
        self.chk_zap = QCheckBox('OWASP ZAP')
        self.chk_zap.setToolTip('Quét toàn diện với OWASP ZAP')
        url_layout.addWidget(self.chk_zap)
        
        self.btn_scan = QPushButton('🔍 Quét Nâng Cao')
        self.btn_scan.setObjectName('dangerBtn')
        self.btn_scan.setMinimumWidth(140)
        self.btn_scan.clicked.connect(self.start_scan)
        url_layout.addWidget(self.btn_scan)
        
        self.btn_stop = QPushButton('■ Dừng')
        self.btn_stop.clicked.connect(self.stop_scan)
        self.btn_stop.setEnabled(False)
        url_layout.addWidget(self.btn_stop)
        
        url_group.setLayout(url_layout)
        layout.addWidget(url_group)
        
        # Stats + Gauge
        stats_frame = QFrame()
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(12)
        
        # Severity badges
        badges_grid = QGridLayout()
        badges_grid.setSpacing(8)
        
        badge_configs = [
            ('critical', 'CRITICAL', AppTheme.ERROR),
            ('high', 'HIGH', '#FF6B6B'),
            ('medium', 'MEDIUM', AppTheme.WARNING),
            ('low', 'LOW', AppTheme.INFO),
        ]
        
        self.badges = {}
        for i, (key, label, color) in enumerate(badge_configs):
            badge = SeverityBadge(label, color)
            self.badges[key] = badge
            badges_grid.addWidget(badge, 0, i)
        
        stats_layout.addLayout(badges_grid)
        
        # Gauge
        gauge_container = QFrame()
        gauge_container.setStyleSheet(f"""
            QFrame {{
                background: {AppTheme.BG_CARD};
                border-radius: 12px;
                border: 1px solid {AppTheme.BORDER};
                padding: 15px;
            }}
        """)
        gauge_layout = QVBoxLayout()
        
        self.gauge = SecurityGauge()
        gauge_layout.addWidget(self.gauge, 0, Qt.AlignmentFlag.AlignCenter)
        
        self.gauge_label = QLabel('Chưa có dữ liệu')
        self.gauge_label.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-size: 11px;")
        self.gauge_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        gauge_layout.addWidget(self.gauge_label)
        
        gauge_container.setLayout(gauge_layout)
        gauge_container.setFixedWidth(220)
        stats_layout.addWidget(gauge_container)
        
        stats_frame.setLayout(stats_layout)
        layout.addWidget(stats_frame)
        
        # Progress
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        
        # Results Table + Log
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['Mức độ', 'Lỗ hổng', 'Vị trí', 'Khuyến nghị', 'CWE'])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(0, 120)
        self.table.setColumnWidth(1, 200)
        self.table.setColumnWidth(2, 200)
        self.table.setColumnWidth(3, 250)
        self.table.setColumnWidth(4, 70)
        self.table.setAlternatingRowColors(True)
        splitter.addWidget(self.table)
        
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(120)
        self.log.setPlaceholderText("📋 Nhật ký quét sẽ hiển thị ở đây...")
        splitter.addWidget(self.log)
        
        layout.addWidget(splitter, 1)
        
        # Status info
        info_layout = QHBoxLayout()
        
        self.sqlmap_status = QLabel('SQLMap: ⚠️ Chưa kiểm tra')
        self.sqlmap_status.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; font-size: 10px;")
        info_layout.addWidget(self.sqlmap_status)
        
        self.zap_status = QLabel('OWASP ZAP: ⚠️ Chưa kiểm tra')
        self.zap_status.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; font-size: 10px;")
        info_layout.addWidget(self.zap_status)
        
        info_layout.addStretch()
        
        layout.addLayout(info_layout)
        
        self.setLayout(layout)
        
        # Kiểm tra SQLMap và ZAP
        self.check_tools_availability()
    
    def check_tools_availability(self):
        """Kiểm tra SQLMap và ZAP có sẵn không"""
        try:
            from core.advanced_security import SQLMapIntegration
            sqlmap = SQLMapIntegration()
            if sqlmap.is_sqlmap_installed():
                self.sqlmap_status.setText('SQLMap: ✅ Sẵn sàng')
                self.sqlmap_status.setStyleSheet(f"color: {AppTheme.SUCCESS}; font-size: 10px;")
            else:
                self.sqlmap_status.setText('SQLMap: ❌ Chưa cài đặt')
                self.sqlmap_status.setStyleSheet(f"color: {AppTheme.ERROR}; font-size: 10px;")
                self.chk_sqlmap.setEnabled(False)
        except:
            self.chk_sqlmap.setEnabled(False)
        
        try:
            from core.advanced_security import ZAPIntegration
            zap = ZAPIntegration()
            if zap.zap_available:
                self.zap_status.setText('OWASP ZAP: ✅ Sẵn sàng')
                self.zap_status.setStyleSheet(f"color: {AppTheme.SUCCESS}; font-size: 10px;")
            else:
                self.zap_status.setText('OWASP ZAP: ⚠️ Chưa chạy')
                self.zap_status.setStyleSheet(f"color: {AppTheme.WARNING}; font-size: 10px;")
        except:
            self.chk_zap.setEnabled(False)
    
    def start_scan(self):
        url = self.url_input.text().strip()
        if not url:
            return
        
        self.table.setRowCount(0)
        self.log.clear()
        self.scan_results = []
        
        for badge in self.badges.values():
            badge.set_count(0)
        
        self.gauge.setValue(0)
        self.gauge_label.setText('Đang quét...')
        
        self.btn_scan.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_export.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setValue(0)
        
        use_sqlmap = self.chk_sqlmap.isChecked() and self.chk_sqlmap.isEnabled()
        use_zap = self.chk_zap.isChecked() and self.chk_zap.isEnabled()
        
        self.worker = SecurityScanWorker(url, use_sqlmap, use_zap)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.result.connect(self.add_result)
        self.worker.log.connect(self.log.append)
        self.worker.finished.connect(self.scan_finished)
        self.worker.start()
        
        self.log.append(f"🚀 Bắt đầu quét lúc {datetime.now().strftime('%H:%M:%S')}")
        if use_sqlmap:
            self.log.append("   + SQLMap enabled")
        if use_zap:
            self.log.append("   + OWASP ZAP enabled")
    
    def stop_scan(self):
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
            self.log.append("\n⏹️ Quét đã bị dừng!")
        self.scan_finished({"score": 0, "critical": 0, "high": 0, "medium": 0, "low": 0, "total": 0, "recommendations": []})
    
    def add_result(self, vuln):
        self.scan_results.append(vuln)
        
        row = self.table.rowCount()
        self.table.insertRow(row)
        
        level = vuln.get("level", "INFO")
        level_item = QTableWidgetItem(level)
        level_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        
        if "CRITICAL" in level:
            level_item.setForeground(QColor(AppTheme.ERROR))
            level_item.setBackground(QColor(239, 68, 68, 25))
        elif "HIGH" in level:
            level_item.setForeground(QColor("#FF6B6B"))
            level_item.setBackground(QColor(255, 107, 107, 20))
        elif "MEDIUM" in level:
            level_item.setForeground(QColor(AppTheme.WARNING))
        else:
            level_item.setForeground(QColor(AppTheme.INFO))
        
        self.table.setItem(row, 0, level_item)
        self.table.setItem(row, 1, QTableWidgetItem(vuln.get("name", "")))
        self.table.setItem(row, 2, QTableWidgetItem(vuln.get("location", "")))
        self.table.setItem(row, 3, QTableWidgetItem(vuln.get("recommendation", "")))
        self.table.setItem(row, 4, QTableWidgetItem(vuln.get("cwe_id", "")))
    
    def scan_finished(self, summary):
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_export.setEnabled(True)
        self.progress.setVisible(False)
        
        self.badges['critical'].set_count(summary.get('critical', 0))
        self.badges['high'].set_count(summary.get('high', 0))
        self.badges['medium'].set_count(summary.get('medium', 0))
        self.badges['low'].set_count(summary.get('low', 0))
        
        score = summary.get('score', 0)
        self.gauge.setValue(score)
        
        if score >= 80:
            self.gauge_label.setText('🟢 Bảo mật tốt')
        elif score >= 50:
            self.gauge_label.setText('🟡 Cần cải thiện')
        else:
            self.gauge_label.setText('🔴 Nguy cơ cao')
        
        self.log.append(f"\n✅ Quét hoàn tất lúc {datetime.now().strftime('%H:%M:%S')}")
        
        # Hiển thị recommendations
        recs = summary.get('recommendations', [])
        if recs:
            self.log.append("\n📋 Khuyến nghị:")
            for rec in recs:
                self.log.append(f"  • {rec}")
    
    def clear_results(self):
        self.table.setRowCount(0)
        self.log.clear()
        self.scan_results = []
        
        for badge in self.badges.values():
            badge.set_count(0)
        
        self.gauge.setValue(0)
        self.gauge_label.setText('Chưa có dữ liệu')
        self.btn_export.setEnabled(False)
    
    def export_report(self):
        if not self.scan_results:
            return
        
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Xuất báo cáo bảo mật",
            f"security_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            "JSON Files (*.json)"
        )
        
        if filepath:
            report = {
                "export_time": datetime.now().isoformat(),
                "url": self.url_input.text(),
                "total_vulnerabilities": len(self.scan_results),
                "vulnerabilities": self.scan_results
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            QMessageBox.information(self, "Thành công", f"Báo cáo đã được xuất ra:\n{filepath}")