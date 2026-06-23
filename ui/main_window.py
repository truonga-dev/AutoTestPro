# ui/main_window.py
"""Cửa sổ chính AutoTestPro v3.0"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import sys
from datetime import datetime
from .widgets.dashboard import DashboardWidget
from .widgets.web_tester import WebTesterWidget
from .widgets.security import SecurityWidget
from .widgets.performance import PerformanceWidget
from .widgets.reports import ReportsWidget
from .styles.theme import AppTheme, AppStyles

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AutoTestPro v3.0 - Professional Testing Suite")
        self.setMinimumSize(1050, 700)
        screen = QApplication.primaryScreen().availableGeometry()
        if screen.width() < 1400:
            self.showMaximized()
        self.setStyleSheet(AppStyles.MAIN)
        self._setup_ui()
    def _setup_ui(self):
        # Menu
        menubar = self.menuBar()
        file_menu = menubar.addMenu("&File")
        file_menu.addAction("Exit", self.close)
        view_menu = menubar.addMenu("&View")
        for i, name in enumerate(["Dashboard", "Web Test", "Security", "Performance", "Reports"]):
            action = QAction(name, self)
            action.triggered.connect(lambda checked, idx=i: self.tabs.setCurrentIndex(idx))
            view_menu.addAction(action)
        help_menu = menubar.addMenu("&Help")
        help_menu.addAction("About", lambda: QMessageBox.about(self, "About", "AutoTestPro v3.0"))
        # Toolbar
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        for i, name in enumerate(["Dashboard", "Web", "Security", "Perf", "Reports"]):
            btn = QToolButton()
            btn.setText(name)
            btn.clicked.connect(lambda checked, idx=i: self.tabs.setCurrentIndex(idx))
            toolbar.addWidget(btn)
        # Central tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.addTab(DashboardWidget(), "⊞ Dashboard")
        self.tabs.addTab(WebTesterWidget(), "🌐 Web Test")
        self.tabs.addTab(SecurityWidget(), "🛡️ Security")
        self.tabs.addTab(PerformanceWidget(), "⚡ Performance")
        self.tabs.addTab(ReportsWidget(), "📊 Reports")
        self.setCentralWidget(self.tabs)
        # Status bar
        status = QStatusBar()
        self.status_label = QLabel("Ready")
        status.addWidget(self.status_label)
        self.setStatusBar(status)