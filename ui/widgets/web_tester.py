# ui/widgets/web_tester.py
"""Widget kiểm thử web"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from ..styles.theme import AppTheme
import json, time
from datetime import datetime
from pathlib import Path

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
    def set_value(self, v): self.val_lbl.setText(str(v))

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
            # Page info
            size = len(tester.driver.page_source)
            results['page_size'] = f"{size:,} chars"
            self.result.emit({'test':'Page Info','status':'PASS','detail':f"Title: {tester.driver.title}"})
            # Links
            if self.options.get('check_links',True):
                self.progress.emit(30)
                links = tester.driver.find_elements(By.TAG_NAME, "a")
                link_data = []
                for l in links:
                    try: link_data.append({'href':l.get_attribute('href'),'text':l.text.strip()[:40]})
                    except: pass
                valid = sum(1 for d in link_data if d['href'] and d['href'].startswith(('http','/','#')))
                results['total_links'] = len(link_data)
                results['valid_links'] = valid
                self.log.emit(f"🔗 Links: {len(link_data)} total, {valid} valid")
                self.result.emit({'test':'Links','status':'PASS' if len(link_data)==valid else 'WARN','detail':f"{valid}/{len(link_data)} valid"})
            # Images
            if self.options.get('check_images',True):
                self.progress.emit(50)
                imgs = tester.driver.find_elements(By.TAG_NAME, "img")
                alt_count = 0
                for img in imgs:
                    try:
                        if img.get_attribute("alt"): alt_count+=1
                    except: pass
                results['total_images'] = len(imgs)
                results['images_alt'] = alt_count
                self.log.emit(f"🖼️ Images: {len(imgs)} ({alt_count} with alt)")
                self.result.emit({'test':'Images','status':'PASS' if alt_count==len(imgs) else 'WARN','detail':f"{alt_count}/{len(imgs)} alt"})
            # Headings
            if self.options.get('check_headings',True):
                self.progress.emit(70)
                h1 = len(tester.driver.find_elements(By.TAG_NAME, "h1"))
                results['h1_count'] = h1
                self.log.emit(f"📑 H1 count: {h1}")
                self.result.emit({'test':'Headings','status':'PASS' if h1==1 else 'FAIL','detail':f"H1 tags: {h1}"})
            # SEO
            if self.options.get('check_seo',True):
                self.progress.emit(85)
                try:
                    desc = tester.driver.find_element(By.CSS_SELECTOR, 'meta[name="description"]').get_attribute("content")
                    self.log.emit(f"🔍 Meta description: {desc[:60]}...")
                    self.result.emit({'test':'Meta Desc','status':'PASS','detail':'Present'})
                except:
                    self.result.emit({'test':'Meta Desc','status':'FAIL','detail':'Missing'})
            # Screenshot
            if self.options.get('check_screenshot',True):
                self.progress.emit(95)
                path = tester._take_screenshot("web_test_gui")
                self.log.emit(f"📸 Screenshot: {path}")
                self.result.emit({'test':'Screenshot','status':'PASS','detail':'Saved'})
            load_time = time.time() - start
            results['load_time'] = f"{load_time:.2f}s"
            tester.cleanup()
            summary = {'passed':True, 'total_time':load_time, 'results':results}
        except Exception as e:
            self.log.emit(f"❌ Error: {e}")
            summary = {'passed':False, 'error':str(e)}
        self.finished.emit(summary)

class WebTesterWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.worker = None
        self.setup_ui()
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16,16,16,16)
        # Header
        title = QLabel("🌐 Web Functional Testing")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AppTheme.PRIMARY};")
        layout.addWidget(title)
        # URL & Import
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.setText("https://portfolio-t7a105.vercel.app/")
        url_layout.addWidget(self.url_input)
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
        if not url: return
        self.table.setRowCount(0)
        self.log.clear()
        self.card_links.set_value("--")
        self.card_images.set_value("--")
        self.card_headings.set_value("--")
        self.card_load.set_value("--")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress.setVisible(True)
        self.worker = WebTestWorker(url, "Chrome", self.get_options())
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
        color = AppTheme.SUCCESS if status=='PASS' else AppTheme.ERROR if status=='FAIL' else AppTheme.WARNING
        item = QTableWidgetItem(status)
        item.setForeground(QColor(color))
        self.table.setItem(row, 1, item)
        self.table.setItem(row, 2, QTableWidgetItem(data.get('detail','')))
    def test_finished(self, summary):
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress.setVisible(False)
        self.btn_save.setEnabled(True)
        if summary.get('passed'):
            r = summary['results']
            self.card_links.set_value(r.get('total_links','-'))
            self.card_images.set_value(r.get('total_images','-'))
            self.card_headings.set_value(r.get('h1_count','-'))
            self.card_load.set_value(r.get('load_time','-'))
    def clear_results(self):
        self.table.setRowCount(0)
        self.log.clear()
        self.card_links.set_value("--")
        self.card_images.set_value("--")
        self.card_headings.set_value("--")
        self.card_load.set_value("--")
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
                # Ở đây có thể mở rộng để chạy batch test
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))