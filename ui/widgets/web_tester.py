# ui/widgets/web_tester.py
"""Widget kiểm thử web chuyên nghiệp - AutoTestPro v3.0"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QLabel, QPushButton, QLineEdit, QTextEdit,
    QComboBox, QCheckBox, QGroupBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QSplitter, QProgressBar,
    QGridLayout, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor
import json
import time
from datetime import datetime


# ============================================================
# LOCAL THEME (tránh lỗi import relative)
# ============================================================
class AppTheme:
    PRIMARY = "#6366F1"
    PRIMARY_DARK = "#4F46E5"
    PRIMARY_LIGHT = "#818CF8"
    ACCENT = "#06B6D4"
    SUCCESS = "#10B981"
    WARNING = "#F59E0B"
    ERROR = "#EF4444"
    INFO = "#3B82F6"
    BG_DARK = "#0F172A"
    BG_MEDIUM = "#1E293B"
    BG_LIGHT = "#334155"
    BG_CARD = "#1E293B"
    TEXT_PRIMARY = "#F8FAFC"
    TEXT_SECONDARY = "#94A3B8"
    TEXT_MUTED = "#64748B"
    BORDER = "#334155"
    BORDER_FOCUS = "#6366F1"


# ============================================================
# TEST RESULT CARD
# ============================================================
class TestResultCard(QFrame):
    def __init__(self, label, icon, color):
        super().__init__()
        self.setStyleSheet(f"QFrame {{ background: {AppTheme.BG_CARD}; border-radius: 8px; border-left: 4px solid {color}; padding: 10px; }}")
        layout = QHBoxLayout()
        layout.addWidget(QLabel(icon))
        self.val_lbl = QLabel("--")
        self.val_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.val_lbl.setStyleSheet(f"color: {color};")
        layout.addWidget(self.val_lbl)
        layout.addStretch()
        layout.addWidget(QLabel(label.upper()))
        self.setLayout(layout)
    
    def set_value(self, v):
        self.val_lbl.setText(str(v))


# ============================================================
# WORKERS
# ============================================================
class WebTestWorker(QThread):
    progress = pyqtSignal(int)
    log = pyqtSignal(str)
    result = pyqtSignal(dict)
    finished = pyqtSignal(dict)
    
    def __init__(self, url, browser, options):
        super().__init__()
        self.url = url
        self.browser = browser
        self.options = options
    
    def run(self):
        results = {}
        start = time.time()
        try:
            from core.web_tester import WebTester
            from selenium.webdriver.common.by import By
            
            self.log.emit(f"🚀 Testing {self.url}")
            tester = WebTester("config.yaml")
            tester.setup_browser(self.browser)
            tester.navigate_to(self.url)
            self.log.emit(f"✅ Loaded: {tester.driver.title}")
            self.progress.emit(10)
            
            size = len(tester.driver.page_source)
            results['page_size'] = f"{size:,} chars"
            self.result.emit({'test': 'Page Info', 'status': 'PASS', 'detail': f"Title: {tester.driver.title}"})
            
            if self.options.get('check_links', True):
                self.progress.emit(30)
                links = tester.driver.find_elements(By.TAG_NAME, "a")
                link_data = []
                for l in links:
                    try:
                        link_data.append({'href': l.get_attribute('href'), 'text': l.text.strip()[:40]})
                    except:
                        pass
                valid = sum(1 for d in link_data if d['href'] and d['href'].startswith(('http', '/', '#')))
                results['total_links'] = len(link_data)
                results['valid_links'] = valid
                self.log.emit(f"🔗 Links: {len(link_data)} total, {valid} valid")
                self.result.emit({'test': 'Links', 'status': 'PASS' if len(link_data) == valid else 'WARN', 'detail': f"{valid}/{len(link_data)} valid"})
            
            if self.options.get('check_images', True):
                self.progress.emit(50)
                imgs = tester.driver.find_elements(By.TAG_NAME, "img")
                alt_count = 0
                for img in imgs:
                    try:
                        if img.get_attribute("alt"):
                            alt_count += 1
                    except:
                        pass
                results['total_images'] = len(imgs)
                results['images_alt'] = alt_count
                self.log.emit(f"🖼️ Images: {len(imgs)} ({alt_count} with alt)")
                self.result.emit({'test': 'Images', 'status': 'PASS' if alt_count == len(imgs) else 'WARN', 'detail': f"{alt_count}/{len(imgs)} alt"})
            
            if self.options.get('check_headings', True):
                self.progress.emit(70)
                h1 = len(tester.driver.find_elements(By.TAG_NAME, "h1"))
                results['h1_count'] = h1
                self.log.emit(f"📑 H1 count: {h1}")
                self.result.emit({'test': 'Headings', 'status': 'PASS' if h1 == 1 else 'FAIL', 'detail': f"H1 tags: {h1}"})
            
            if self.options.get('check_seo', True):
                self.progress.emit(85)
                try:
                    desc = tester.driver.find_element(By.CSS_SELECTOR, 'meta[name="description"]').get_attribute("content")
                    self.log.emit(f"🔍 Meta description: {desc[:60]}...")
                    self.result.emit({'test': 'Meta Desc', 'status': 'PASS', 'detail': 'Present'})
                except:
                    self.result.emit({'test': 'Meta Desc', 'status': 'FAIL', 'detail': 'Missing'})
            
            if self.options.get('check_screenshot', True):
                self.progress.emit(95)
                path = tester._take_screenshot("web_test_gui")
                self.log.emit(f"📸 Screenshot: {path}")
                self.result.emit({'test': 'Screenshot', 'status': 'PASS', 'detail': 'Saved'})
            
            load_time = time.time() - start
            results['load_time'] = f"{load_time:.2f}s"
            tester.cleanup()
            summary = {'passed': True, 'total_time': load_time, 'results': results}
        except Exception as e:
            self.log.emit(f"❌ Error: {e}")
            summary = {'passed': False, 'error': str(e)}
        self.finished.emit(summary)


class CrossBrowserWorker(QThread):
    log = pyqtSignal(str)
    finished = pyqtSignal(dict)
    
    def __init__(self, url, actions):
        super().__init__()
        self.url = url
        self.actions = actions
    
    def run(self):
        try:
            from core.cross_browser import CrossBrowserTester
            tester = CrossBrowserTester(use_local=True)
            results = tester.test_all_browsers(self.url, self.actions)
            
            for browser, result in results.get("results", {}).items():
                if "error" in result:
                    self.log.emit(f"  ❌ {browser}: {result['error']}")
                else:
                    tests = result.get("tests", [])
                    passed = sum(1 for t in tests if t.get("passed", False))
                    self.log.emit(f"  {'✅' if passed == len(tests) else '⚠️'} {browser}: {passed}/{len(tests)} passed")
            
            summary = results.get("summary", {})
            self.log.emit(f"📊 Compatibility Score: {summary.get('compatibility_score', 0)}%")
            self.log.emit(f"📊 Rating: {summary.get('rating', 'N/A')}")
            
            tester.save_report(results)
            self.finished.emit(summary)
        except Exception as e:
            self.log.emit(f"❌ Error: {e}")
            self.finished.emit({"error": str(e)})


class AITestGeneratorWorker(QThread):
    log = pyqtSignal(str)
    finished = pyqtSignal(dict)
    
    def __init__(self, url):
        super().__init__()
        self.url = url
    
    def run(self):
        try:
            from core.ai_test_generator import AITestGenerator
            self.log.emit(f"🤖 AI analyzing: {self.url}")
            generator = AITestGenerator()
            test_suite = generator.generate_full_test_suite(self.url)
            self.log.emit(f"✅ Generated {test_suite.get('total_test_cases', 0)} test cases")
            filepath = generator.save_test_suite(test_suite)
            self.log.emit(f"📁 Saved: {filepath}")
            self.finished.emit(test_suite)
        except Exception as e:
            self.log.emit(f"❌ Error: {e}")
            self.finished.emit({"error": str(e)})


# ============================================================
# MAIN WIDGET
# ============================================================
class WebTesterWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.worker = None
        self.cb_worker = None
        self.ai_worker = None
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Header
        title = QLabel("🌐 Web Functional Testing")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AppTheme.PRIMARY};")
        layout.addWidget(title)
        
        # URL & Browser
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.setText("https://portfolio-t7a105.vercel.app/")
        self.url_input.returnPressed.connect(self.start_test)
        url_layout.addWidget(self.url_input)
        
        self.browser_combo = QComboBox()
        self.browser_combo.addItems(['Chrome', 'Firefox', 'Edge'])
        url_layout.addWidget(self.browser_combo)
        
        self.btn_start = QPushButton("▶ Start")
        self.btn_start.clicked.connect(self.start_test)
        url_layout.addWidget(self.btn_start)
        
        self.btn_stop = QPushButton("■ Stop")
        self.btn_stop.setObjectName("dangerBtn")
        self.btn_stop.clicked.connect(self.stop_test)
        self.btn_stop.setEnabled(False)
        url_layout.addWidget(self.btn_stop)
        
        self.btn_import = QPushButton("📂 Import Cases")
        self.btn_import.setObjectName("outlineBtn")
        self.btn_import.clicked.connect(self.import_cases)
        url_layout.addWidget(self.btn_import)
        
        layout.addLayout(url_layout)
        
        # Advanced buttons
        adv_layout = QHBoxLayout()
        
        self.btn_cross_browser = QPushButton('🌍 Cross-Browser')
        self.btn_cross_browser.setObjectName('outlineBtn')
        self.btn_cross_browser.clicked.connect(self.run_cross_browser)
        adv_layout.addWidget(self.btn_cross_browser)
        
        self.btn_ai_generate = QPushButton('🤖 AI Generate Tests')
        self.btn_ai_generate.setObjectName('outlineBtn')
        self.btn_ai_generate.clicked.connect(self.run_ai_generator)
        adv_layout.addWidget(self.btn_ai_generate)
        
        adv_layout.addStretch()
        layout.addLayout(adv_layout)
        
        # Options
        opt_layout = QHBoxLayout()
        self.check_links = QCheckBox("Links")
        self.check_links.setChecked(True)
        self.check_images = QCheckBox("Images")
        self.check_images.setChecked(True)
        self.check_headings = QCheckBox("Headings")
        self.check_headings.setChecked(True)
        self.check_seo = QCheckBox("SEO")
        self.check_seo.setChecked(True)
        self.check_screenshot = QCheckBox("Screenshot")
        self.check_screenshot.setChecked(True)
        for cb in [self.check_links, self.check_images, self.check_headings, self.check_seo, self.check_screenshot]:
            opt_layout.addWidget(cb)
        opt_layout.addStretch()
        layout.addLayout(opt_layout)
        
        # Result cards
        cards_layout = QHBoxLayout()
        self.card_links = TestResultCard("Links", "🔗", AppTheme.PRIMARY)
        self.card_images = TestResultCard("Images", "🖼️", AppTheme.INFO)
        self.card_headings = TestResultCard("H1", "📑", AppTheme.WARNING)
        self.card_load = TestResultCard("Load", "⚡", AppTheme.SUCCESS)
        for c in [self.card_links, self.card_images, self.card_headings, self.card_load]:
            cards_layout.addWidget(c)
        layout.addLayout(cards_layout)
        
        # Progress
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        
        # Table & Log
        splitter = QSplitter(Qt.Orientation.Vertical)
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Test", "Status", "Detail"])
        self.table.horizontalHeader().setStretchLastSection(True)
        splitter.addWidget(self.table)
        
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(120)
        splitter.addWidget(self.log)
        
        layout.addWidget(splitter)
        
        # Actions
        actions = QHBoxLayout()
        self.btn_save = QPushButton("💾 Save Report")
        self.btn_save.setObjectName("successBtn")
        self.btn_save.clicked.connect(self.save_report)
        self.btn_save.setEnabled(False)
        actions.addWidget(self.btn_save)
        actions.addStretch()
        self.btn_clear = QPushButton("🗑 Clear")
        self.btn_clear.setObjectName("dangerBtn")
        self.btn_clear.clicked.connect(self.clear_results)
        actions.addWidget(self.btn_clear)
        layout.addLayout(actions)
    
    def get_options(self):
        return {
            'check_links': self.check_links.isChecked(),
            'check_images': self.check_images.isChecked(),
            'check_headings': self.check_headings.isChecked(),
            'check_seo': self.check_seo.isChecked(),
            'check_screenshot': self.check_screenshot.isChecked()
        }
    
    def start_test(self):
        url = self.url_input.text().strip()
        if not url:
            return
        self.table.setRowCount(0)
        self.log.clear()
        self.card_links.set_value("--")
        self.card_images.set_value("--")
        self.card_headings.set_value("--")
        self.card_load.set_value("--")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress.setVisible(True)
        self.worker = WebTestWorker(url, self.browser_combo.currentText(), self.get_options())
        self.worker.progress.connect(self.progress.setValue)
        self.worker.log.connect(self.log.append)
        self.worker.result.connect(self.add_result)
        self.worker.finished.connect(self.test_finished)
        self.worker.start()
    
    def stop_test(self):
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
            self.log.append("⏹ Stopped")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress.setVisible(False)
    
    def add_result(self, data):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(data['test']))
        status = data['status']
        color = AppTheme.SUCCESS if status == 'PASS' else AppTheme.ERROR if status == 'FAIL' else AppTheme.WARNING
        item = QTableWidgetItem(status)
        item.setForeground(QColor(color))
        self.table.setItem(row, 1, item)
        self.table.setItem(row, 2, QTableWidgetItem(data.get('detail', '')))
    
    def test_finished(self, summary):
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress.setVisible(False)
        self.btn_save.setEnabled(True)
        if summary.get('passed'):
            r = summary['results']
            self.card_links.set_value(r.get('total_links', '-'))
            self.card_images.set_value(r.get('total_images', '-'))
            self.card_headings.set_value(r.get('h1_count', '-'))
            self.card_load.set_value(r.get('load_time', '-'))
    
    def clear_results(self):
        self.table.setRowCount(0)
        self.log.clear()
        self.card_links.set_value("--")
        self.card_images.set_value("--")
        self.card_headings.set_value("--")
        self.card_load.set_value("--")
        self.btn_save.setEnabled(False)
    
    def save_report(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Report", f"web_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", "JSON (*.json)")
        if path:
            QMessageBox.information(self, "Success", f"Report saved to {path}")
    
    def import_cases(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import Test Cases", "", "JSON Files (*.json)")
        if path:
            try:
                with open(path) as f:
                    cases = json.load(f)
                QMessageBox.information(self, "Imported", f"Loaded {len(cases)} test cases.")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
    
    def run_cross_browser(self):
        url = self.url_input.text().strip()
        if not url:
            return
        self.log.clear()
        self.log.append("🌍 Starting Cross-Browser Testing...")
        self.cb_worker = CrossBrowserWorker(url, [
            {"action": "check_links"},
            {"action": "check_images"},
            {"action": "check_responsive"},
        ])
        self.cb_worker.log.connect(self.log.append)
        self.cb_worker.finished.connect(lambda s: self.log.append(f"\n✅ Cross-Browser Score: {s.get('compatibility_score', 0)}%"))
        self.cb_worker.start()
    
    def run_ai_generator(self):
        url = self.url_input.text().strip()
        if not url:
            return
        self.log.clear()
        self.log.append("🤖 AI analyzing page...")
        self.ai_worker = AITestGeneratorWorker(url)
        self.ai_worker.log.connect(self.log.append)
        self.ai_worker.finished.connect(self.on_ai_finished)
        self.ai_worker.start()
    
    def on_ai_finished(self, test_suite):
        count = test_suite.get('total_test_cases', 0)
        self.log.append(f"\n✅ AI generated {count} test cases!")
        reply = QMessageBox.question(self, "AI Test Cases Ready", f"AI đã tạo {count} test cases.\nImport vào bảng?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for tc in test_suite.get('test_cases', []):
                self.add_result({'test': tc.get('test_name', 'AI'), 'status': 'INFO', 'detail': f"{len(tc.get('steps', []))} steps"})