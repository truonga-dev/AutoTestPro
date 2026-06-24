# ui/main_window.py
"""Cửa sổ chính AutoTestPro v3.0 - Tích hợp đầy đủ"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
import sys
from datetime import datetime
from pathlib import Path

from .widgets.dashboard import DashboardWidget
from .widgets.web_tester import WebTesterWidget
from .widgets.security import SecurityWidget
from .widgets.performance import PerformanceWidget
from .widgets.reports import ReportsWidget
from .styles.theme import AppTheme, AppStyles
from .styles.icons import AppIcons


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About AutoTestPro")
        self.setFixedSize(450, 400)
        self.setStyleSheet(f"QDialog {{ background-color: {AppTheme.BG_DARK}; color: {AppTheme.TEXT_PRIMARY}; }}")
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("🚀 AutoTestPro v3.0")
        title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AppTheme.PRIMARY};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        desc = QLabel("Professional Automated Testing Suite\nSQLMap + OWASP ZAP + AI + Cross-Browser")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-size: 11px;")
        layout.addWidget(desc)
        
        features = QLabel(f"""
        <div style='background: {AppTheme.BG_MEDIUM}; border-radius: 8px; padding: 12px;'>
            <b style='color: {AppTheme.PRIMARY};'>✨ Modules:</b><br>
            <span style='color: {AppTheme.TEXT_SECONDARY}; font-size: 10px;'>
            🌐 Web Testing (Selenium + Cross-Browser)<br>
            🛡️ Security (SQLMap + ZAP + Advanced)<br>
            ⚡ Performance (Real-time Chart)<br>
            🤖 AI Test Generator<br>
            📊 Reports Manager
            </span>
        </div>
        """)
        layout.addWidget(features)
        
        footer = QLabel("© 2024 AutoTestPro Team • MIT License")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet(f"color: {AppTheme.TEXT_MUTED}; font-size: 10px;")
        layout.addWidget(footer)
        
        self.setLayout(layout)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AutoTestPro v3.0 - Professional Testing Suite")
        self.setMinimumSize(1050, 700)
        
        screen = QApplication.primaryScreen().availableGeometry()
        if screen.width() < 1400:
            self.showMaximized()
        
        self.setStyleSheet(AppStyles.MAIN)
        self.setup_menu_bar()
        self.setup_tool_bar()
        self.setup_status_bar()
        self.setup_central_widget()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(1000)
        
        self.statusBar().showMessage(f"✅ AutoTestPro v3.0 Ready | {datetime.now().strftime('%H:%M:%S')}")
    
    def setup_menu_bar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("📄 &File")
        file_menu.addAction(QAction("💾 Save Report\tCtrl+S", self))
        file_menu.addSeparator()
        exit_action = QAction("🚪 Exit\tAlt+F4", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        test_menu = menubar.addMenu("🧪 &Testing")
        
        web_action = QAction("🌐 Web Test\tCtrl+W", self)
        web_action.triggered.connect(lambda: self.tabs.setCurrentIndex(1))
        test_menu.addAction(web_action)
        
        sec_action = QAction("🛡️ Security Scan\tCtrl+Shift+S", self)
        sec_action.triggered.connect(lambda: self.tabs.setCurrentIndex(2))
        test_menu.addAction(sec_action)
        
        perf_action = QAction("⚡ Performance\tCtrl+P", self)
        perf_action.triggered.connect(lambda: self.tabs.setCurrentIndex(3))
        test_menu.addAction(perf_action)
        
        view_menu = menubar.addMenu("👁 &View")
        for i, (name, shortcut) in enumerate([
            ("⊞ Dashboard", "Ctrl+1"), ("🌐 Web Testing", "Ctrl+2"),
            ("🛡️ Security", "Ctrl+3"), ("⚡ Performance", "Ctrl+4"),
            ("📊 Reports", "Ctrl+5"),
        ]):
            action = QAction(f"{name}\t{shortcut}", self)
            action.triggered.connect(lambda checked, idx=i: self.tabs.setCurrentIndex(idx))
            view_menu.addAction(action)
        
        tools_menu = menubar.addMenu("🔧 &Tools")
        tools_menu.addAction(QAction("⚙️ Settings\tCtrl+,", self))
        
        help_menu = menubar.addMenu("❓ &Help")
        about_action = QAction("ℹ About AutoTestPro", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_tool_bar(self):
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setStyleSheet(f"""
            QToolBar {{ background-color: {AppTheme.BG_MEDIUM}; border-bottom: 1px solid {AppTheme.BORDER}; padding: 4px; spacing: 4px; }}
            QToolButton {{ color: {AppTheme.TEXT_SECONDARY}; padding: 6px 12px; border-radius: 6px; font-weight: 600; font-size: 11px; }}
            QToolButton:hover {{ background-color: {AppTheme.BG_LIGHT}; color: {AppTheme.TEXT_PRIMARY}; }}
        """)
        
        for text, index in [
            ("⊞ Dashboard", 0), ("🌐 Web Test", 1), ("🛡️ Security", 2),
            ("⚡ Performance", 3), ("📊 Reports", 4),
        ]:
            btn = QToolButton()
            btn.setText(text)
            btn.clicked.connect(lambda checked, i=index: self.tabs.setCurrentIndex(i))
            toolbar.addWidget(btn)
        
        toolbar.addSeparator()
        
        run_btn = QToolButton()
        run_btn.setText("▶ Run")
        run_btn.setStyleSheet(f"background-color: {AppTheme.PRIMARY}; color: white; padding: 6px 12px; border-radius: 6px; font-weight: 700;")
        toolbar.addWidget(run_btn)
        
        self.addToolBar(toolbar)
    
    def setup_status_bar(self):
        status = QStatusBar()
        status.setStyleSheet(f"""
            QStatusBar {{ background-color: {AppTheme.BG_MEDIUM}; color: {AppTheme.TEXT_SECONDARY}; border-top: 1px solid {AppTheme.BORDER}; font-size: 11px; padding: 2px 10px; }}
        """)
        
        self.status_label = QLabel("✅ Ready")
        self.status_label.setStyleSheet(f"color: {AppTheme.SUCCESS}; font-weight: 600;")
        status.addWidget(self.status_label)
        
        self.clock_label = QLabel()
        status.addPermanentWidget(self.clock_label)
        
        self.setStatusBar(status)
    
    def setup_central_widget(self):
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        
        try:
            self.dashboard = DashboardWidget()
        except Exception as e:
            self.dashboard = QLabel(f"Dashboard Error: {e}")
        
        try:
            self.web_tester = WebTesterWidget()
        except Exception as e:
            self.web_tester = QLabel(f"WebTester Error: {e}")
        
        try:
            self.security = SecurityWidget()
        except Exception as e:
            self.security = QLabel(f"Security Error: {e}")
        
        try:
            self.performance = PerformanceWidget()
        except Exception as e:
            self.performance = QLabel(f"Performance Error: {e}")
        
        try:
            self.reports = ReportsWidget()
        except Exception as e:
            self.reports = QLabel(f"Reports Error: {e}")
        
        self.tabs.addTab(self.dashboard, "⊞ Dashboard")
        self.tabs.addTab(self.web_tester, "🌐 Web Testing")
        self.tabs.addTab(self.security, "🛡️ Security")
        self.tabs.addTab(self.performance, "⚡ Performance")
        self.tabs.addTab(self.reports, "📊 Reports")
        
        self.setCentralWidget(self.tabs)
    
    def update_clock(self):
        self.clock_label.setText(f"🕐 {datetime.now().strftime('%H:%M:%S %d/%m/%Y')}")
    
    def show_about(self):
        AboutDialog(self).exec()
    
    def closeEvent(self, event):
        reply = QMessageBox.question(self, "🚪 Exit", "Bạn có chắc muốn thoát?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()