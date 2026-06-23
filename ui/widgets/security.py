# ui/widgets/security.py
"""Widget quét bảo mật"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from ..styles.theme import AppTheme
import json, time
from datetime import datetime
from pathlib import Path

class SecurityGauge(QWidget):
    def __init__(self):
        super().__init__()
        self.value = 0
        self.setFixedSize(150,150)
    def setValue(self, v):
        self.value = v
        self.update()
    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        size = min(w,h)-10
        x, y = (w-size)/2, (h-size)/2
        # background
        p.setPen(QPen(QColor(AppTheme.BG_LIGHT), 10, Qt.PenStyle.SolidLine))
        p.drawArc(int(x), int(y), size, size, 135*16, 270*16)
        # value
        color = QColor(AppTheme.SUCCESS) if self.value>=80 else QColor(AppTheme.WARNING) if self.value>=50 else QColor(AppTheme.ERROR)
        p.setPen(QPen(color, 10, Qt.PenStyle.SolidLine))
        angle = int(270 * self.value / 100 * 16)
        p.drawArc(int(x), int(y), size, size, 135*16, -angle)
        # text
        p.setPen(QColor(AppTheme.TEXT_PRIMARY))
        p.setFont(QFont("Segoe UI", size//5, QFont.Weight.Bold))
        p.drawText(QRect(0,0,w,h), Qt.AlignmentFlag.AlignCenter, f"{self.value}%")
        p.end()

class SecurityWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.setup_ui()
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16,16,16,16)
        # Header
        title = QLabel("🛡️ Security Scanner")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AppTheme.ERROR};")
        layout.addWidget(title)
        # URL
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.setText("https://portfolio-t7a105.vercel.app/")
        url_layout.addWidget(self.url_input)
        self.btn_scan = QPushButton("🔍 Scan")
        self.btn_scan.setObjectName("dangerBtn")
        self.btn_scan.clicked.connect(self.start_scan)
        url_layout.addWidget(self.btn_scan)
        self.btn_stop = QPushButton("■ Stop")
        self.btn_stop.clicked.connect(self.stop_scan)
        self.btn_stop.setEnabled(False)
        url_layout.addWidget(self.btn_stop)
        layout.addLayout(url_layout)
        # Gauge and summary
        top = QHBoxLayout()
        self.gauge = SecurityGauge()
        top.addWidget(self.gauge)
        # Severity counts
        sev_layout = QGridLayout()
        self.lbl_crit = QLabel("0")
        self.lbl_crit.setStyleSheet(f"color:{AppTheme.ERROR}; font-weight:bold; font-size:18px;")
        sev_layout.addWidget(QLabel("CRITICAL"),0,0)
        sev_layout.addWidget(self.lbl_crit,0,1)
        self.lbl_high = QLabel("0")
        self.lbl_high.setStyleSheet("color:#FF6B6B; font-weight:bold; font-size:18px;")
        sev_layout.addWidget(QLabel("HIGH"),1,0)
        sev_layout.addWidget(self.lbl_high,1,1)
        self.lbl_med = QLabel("0")
        self.lbl_med.setStyleSheet(f"color:{AppTheme.WARNING}; font-weight:bold; font-size:18px;")
        sev_layout.addWidget(QLabel("MEDIUM"),2,0)
        sev_layout.addWidget(self.lbl_med,2,1)
        top.addLayout(sev_layout)
        top.addStretch()
        layout.addLayout(top)
        # Progress
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Level", "Vulnerability", "Location", "Recommendation"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        # Log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(100)
        layout.addWidget(self.log)
        # Actions
        actions = QHBoxLayout()
        self.btn_export = QPushButton("↗ Export Report")
        self.btn_export.setObjectName("outlineBtn")
        self.btn_export.clicked.connect(self.export_report)
        self.btn_export.setEnabled(False)
        actions.addWidget(self.btn_export)
        actions.addStretch()
        self.btn_clear = QPushButton("🗑 Clear")
        self.btn_clear.setObjectName("dangerBtn")
        self.btn_clear.clicked.connect(self.clear_results)
        actions.addWidget(self.btn_clear)
        layout.addLayout(actions)
    def start_scan(self):
        url = self.url_input.text().strip()
        if not url: return
        self.table.setRowCount(0)
        self.log.clear()
        self.gauge.setValue(0)
        self.lbl_crit.setText("0"); self.lbl_high.setText("0"); self.lbl_med.setText("0")
        self.btn_scan.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress.setVisible(True)
        self.worker = SecurityScanWorker(url)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.result.connect(self.add_result)
        self.worker.log.connect(self.log.append)
        self.worker.finished.connect(self.scan_finished)
        self.worker.start()
    def stop_scan(self):
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
            self.log.append("⏹ Stopped")
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress.setVisible(False)
    def add_result(self, vuln):
        row = self.table.rowCount()
        self.table.insertRow(row)
        level = vuln['level']
        item = QTableWidgetItem(level)
        if 'CRITICAL' in level: item.setForeground(QColor(AppTheme.ERROR))
        elif 'HIGH' in level: item.setForeground(QColor("#FF6B6B"))
        elif 'MEDIUM' in level: item.setForeground(QColor(AppTheme.WARNING))
        else: item.setForeground(QColor(AppTheme.INFO))
        self.table.setItem(row, 0, item)
        self.table.setItem(row, 1, QTableWidgetItem(vuln['name']))
        self.table.setItem(row, 2, QTableWidgetItem(vuln['location']))
        self.table.setItem(row, 3, QTableWidgetItem(vuln['recommendation']))
    def scan_finished(self, summary):
        self.btn_scan.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress.setVisible(False)
        self.btn_export.setEnabled(True)
        self.gauge.setValue(summary['score'])
        self.lbl_crit.setText(str(summary['critical']))
        self.lbl_high.setText(str(summary['high']))
        self.lbl_med.setText(str(summary['medium']))
    def clear_results(self):
        self.table.setRowCount(0)
        self.log.clear()
        self.gauge.setValue(0)
    def export_report(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export Report", f"security_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", "JSON (*.json)")
        if path: QMessageBox.information(self, "Success", f"Exported to {path}")

class SecurityScanWorker(QThread):
    progress = pyqtSignal(int)
    result = pyqtSignal(dict)
    log = pyqtSignal(str)
    finished = pyqtSignal(dict)
    def __init__(self, url):
        super().__init__()
        self.url = url
    def run(self):
        from core.security_scanner import SecurityScanner
        from collections import Counter
        self.log.emit(f"🔍 Scanning {self.url}")
        scanner = SecurityScanner(self.url)
        vulns = scanner.run_full_scan()
        level_counts = Counter()
        for v in vulns:
            level = v.level.value
            if 'CRITICAL' in level: level_counts['critical']+=1
            elif 'HIGH' in level: level_counts['high']+=1
            elif 'MEDIUM' in level: level_counts['medium']+=1
            else: level_counts['low']+=1
            self.result.emit({'name':v.name,'level':level,'location':v.location,'recommendation':v.recommendation})
            self.progress.emit(int((len(level_counts))/max(len(vulns),1)*100))
        score = max(0, 100 - (level_counts['critical']*25 + level_counts['high']*15 + level_counts['medium']*10))
        summary = {'score':score, 'critical':level_counts['critical'], 'high':level_counts['high'], 'medium':level_counts['medium'], 'low':level_counts['low']}
        self.finished.emit(summary)
        # Save report
        try:
            Path("reports").mkdir(exist_ok=True)
            report = {"url":self.url,"time":datetime.now().isoformat(),"summary":summary,"vulns":[{'name':v.name,'level':v.level.value} for v in vulns]}
            with open(f"reports/security_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",'w') as f:
                json.dump(report, f, indent=2)
        except: pass