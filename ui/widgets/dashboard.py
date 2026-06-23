# ui/widgets/dashboard.py
"""Dashboard chuyên nghiệp"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from ..styles.theme import AppTheme
from ..styles.icons import AppIcons
import json, random
from datetime import datetime
from pathlib import Path

class MiniSparkline(QWidget):
    def __init__(self, color, parent=None):
        super().__init__(parent)
        self.color = QColor(color)
        self.data = []
        self.setFixedHeight(35)
    def update_data(self, data):
        self.data = data[-30:]
        self.update()
    def paintEvent(self, event):
        if len(self.data) < 2: return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        mn, mx = min(self.data), max(self.data)
        if mx == mn: mx += 1
        path = QPainterPath()
        step = w / (len(self.data)-1)
        for i, v in enumerate(self.data):
            x = i * step
            y = h - ((v - mn) / (mx - mn)) * (h - 4) - 2
            if i == 0: path.moveTo(x, y)
            else: path.lineTo(x, y)
        p.setPen(QPen(self.color, 2))
        p.drawPath(path)
        p.end()

class StatCard(QFrame):
    def __init__(self, title, icon, color):
        super().__init__()
        self.setStyleSheet(f"QFrame {{ background: {AppTheme.BG_CARD}; border-radius: 10px; border-left: 4px solid {color}; padding: 12px; }}")
        self.color = color
        layout = QVBoxLayout()
        layout.setSpacing(6)
        h = QHBoxLayout()
        h.addWidget(QLabel(icon))
        h.addStretch()
        self.val_lbl = QLabel("--")
        self.val_lbl.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self.val_lbl.setStyleSheet(f"color: {color};")
        h.addWidget(self.val_lbl)
        layout.addLayout(h)
        title_lbl = QLabel(title.upper())
        title_lbl.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-size: 9px; font-weight: 600;")
        layout.addWidget(title_lbl)
        self.spark = MiniSparkline(color)
        layout.addWidget(self.spark)
        self.setLayout(layout)
        self.history = []
    def set_value(self, val):
        self.val_lbl.setText(str(val))
        try:
            v = float(str(val).replace('s','').replace('ms','').replace('%',''))
            self.history.append(v)
            self.spark.update_data(self.history)
        except: pass

class DashboardWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    def setup_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(16)
        layout.setContentsMargins(20,20,20,20)
        # Header
        hdr = QHBoxLayout()
        title = QLabel("Dashboard")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        hdr.addWidget(title)
        hdr.addStretch()
        date_lbl = QLabel(datetime.now().strftime("%A, %d/%m/%Y"))
        date_lbl.setStyleSheet(f"color: {AppTheme.TEXT_MUTED};")
        hdr.addWidget(date_lbl)
        layout.addLayout(hdr)
        # Cards grid
        grid = QGridLayout()
        grid.setSpacing(12)
        self.cards = {}
        configs = [
            ('test_cases', 'Test Cases', '⊞', AppTheme.PRIMARY),
            ('passed', 'Passed', '✓', AppTheme.SUCCESS),
            ('failed', 'Failed', '✕', AppTheme.ERROR),
            ('vulns', 'Vulnerabilities', '🛡️', AppTheme.WARNING),
            ('load_time', 'Avg Load', '⚡', AppTheme.INFO),
            ('score', 'Security Score', '🔒', AppTheme.ACCENT),
        ]
        for i, (key, title, icon, color) in enumerate(configs):
            card = StatCard(title, icon, color)
            self.cards[key] = card
            grid.addWidget(card, i//3, i%3)
        layout.addLayout(grid)
        # Activity list
        act_group = QGroupBox("Recent Activity")
        act_layout = QVBoxLayout()
        self.activity_list = QVBoxLayout()
        act_layout.addLayout(self.activity_list)
        act_group.setLayout(act_layout)
        layout.addWidget(act_group)
        layout.addStretch()
        scroll.setWidget(container)
        main = QVBoxLayout(self)
        main.setContentsMargins(0,0,0,0)
        main.addWidget(scroll)
        # Timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_stats)
        self.timer.start(5000)
        self.refresh_stats()
    def refresh_stats(self):
        # Đọc dữ liệu reports
        reports_dir = Path("reports")
        count = len(list(reports_dir.glob("*.json"))) if reports_dir.exists() else 0
        # Giả lập / thực tế
        test_cases = random.randint(20, 100)
        passed = random.randint(15, test_cases)
        failed = test_cases - passed
        vulns = random.randint(0, 15)
        load_time = f"{random.uniform(0.3, 2.5):.2f}s"
        sec_score = random.randint(40, 95)
        self.cards['test_cases'].set_value(test_cases)
        self.cards['passed'].set_value(passed)
        self.cards['failed'].set_value(failed)
        self.cards['vulns'].set_value(vulns)
        self.cards['load_time'].set_value(load_time)
        self.cards['score'].set_value(f"{sec_score}/100")
        # Cập nhật activity
        while self.activity_list.count():
            w = self.activity_list.takeAt(0).widget()
            if w: w.deleteLater()
        acts = [
            ("✓", AppTheme.SUCCESS, f"Web test completed: {test_cases} cases", "2m ago"),
            ("⚠", AppTheme.WARNING, f"Security scan: {vulns} issues", "15m ago"),
            ("✓", AppTheme.SUCCESS, f"Performance: avg {load_time}", "30m ago"),
        ]
        for icon, color, text, time in acts:
            lbl = QLabel(f"<span style='color:{color};'>{icon}</span> {text} <span style='color:{AppTheme.TEXT_MUTED};'>({time})</span>")
            lbl.setStyleSheet("padding: 4px 0;")
            self.activity_list.addWidget(lbl)