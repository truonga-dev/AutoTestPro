# ui/widgets/performance.py
"""Widget kiểm thử hiệu năng"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from ..styles.theme import AppTheme
import time, requests
from datetime import datetime

class PerfChart(QWidget):
    def __init__(self):
        super().__init__()
        self.data = []
        self.setMinimumHeight(150)
    def add_point(self, v):
        self.data.append(v)
        if len(self.data)>50: self.data.pop(0)
        self.update()
    def clear(self):
        self.data.clear()
        self.update()
    def paintEvent(self, e):
        if len(self.data)<2: return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        margin = 30
        mn, mx = 0, max(self.data)*1.2
        step = (w-2*margin)/(len(self.data)-1)
        path = QPainterPath()
        for i, v in enumerate(self.data):
            x = margin + i*step
            y = margin + (h-2*margin)*(1 - (v-mn)/(mx-mn))
            if i==0: path.moveTo(x,y)
            else: path.lineTo(x,y)
        p.setPen(QPen(QColor(AppTheme.ACCENT), 2))
        p.drawPath(path)
        # fill
        p2 = QPainterPath(path)
        p2.lineTo(margin+step*(len(self.data)-1), h-margin)
        p2.lineTo(margin, h-margin)
        p.fillPath(p2, QColor(6,182,212,40))
        p.end()

class PerformanceWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.setup_ui()
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16,16,16,16)
        title = QLabel("⚡ Performance Testing")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AppTheme.SUCCESS};")
        layout.addWidget(title)
        # URL
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.setText("https://portfolio-t7a105.vercel.app/")
        url_layout.addWidget(self.url_input)
        self.spin_iter = QSpinBox()
        self.spin_iter.setRange(1,100)
        self.spin_iter.setValue(10)
        url_layout.addWidget(QLabel("Iterations:"))
        url_layout.addWidget(self.spin_iter)
        self.btn_start = QPushButton("▶ Start")
        self.btn_start.clicked.connect(self.start_test)
        url_layout.addWidget(self.btn_start)
        self.btn_stop = QPushButton("■ Stop")
        self.btn_stop.setObjectName("dangerBtn")
        self.btn_stop.clicked.connect(self.stop_test)
        self.btn_stop.setEnabled(False)
        url_layout.addWidget(self.btn_stop)
        layout.addLayout(url_layout)
        # Chart
        self.chart = PerfChart()
        layout.addWidget(self.chart)
        # Summary labels
        self.lbl_avg = QLabel("Avg: --")
        self.lbl_min = QLabel("Min: --")
        self.lbl_max = QLabel("Max: --")
        sum_layout = QHBoxLayout()
        for l in [self.lbl_avg, self.lbl_min, self.lbl_max]:
            l.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-weight: bold;")
            sum_layout.addWidget(l)
        layout.addLayout(sum_layout)
        # Progress
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        # Log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(100)
        layout.addWidget(self.log)
    def start_test(self):
        url = self.url_input.text().strip()
        if not url: return
        self.chart.clear()
        self.log.clear()
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress.setVisible(True)
        self.worker = PerfWorker(url, self.spin_iter.value())
        self.worker.progress.connect(self.progress.setValue)
        self.worker.result.connect(self.add_result)
        self.worker.log.connect(self.log.append)
        self.worker.chart_data.connect(self.chart.add_point)
        self.worker.finished.connect(self.test_finished)
        self.worker.start()
    def stop_test(self):
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress.setVisible(False)
    def add_result(self, data):
        if 'summary' in data:
            s = data
            self.lbl_avg.setText(f"Avg: {s['avg']:.3f}s")
            self.lbl_min.setText(f"Min: {s['min']:.3f}s")
            self.lbl_max.setText(f"Max: {s['max']:.3f}s")
    def test_finished(self):
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress.setVisible(False)

class PerfWorker(QThread):
    progress = pyqtSignal(int)
    result = pyqtSignal(dict)
    log = pyqtSignal(str)
    chart_data = pyqtSignal(float)
    finished = pyqtSignal()
    def __init__(self, url, iterations):
        super().__init__()
        self.url = url
        self.iterations = iterations
    def run(self):
        times = []
        for i in range(self.iterations):
            start = time.time()
            try:
                r = requests.get(self.url, timeout=10)
                elapsed = time.time()-start
                times.append(elapsed)
                self.chart_data.emit(elapsed)
                self.log.emit(f"#{i+1}: {elapsed:.3f}s")
            except Exception as e:
                self.log.emit(f"#{i+1}: Error {e}")
            self.progress.emit(int((i+1)/self.iterations*100))
        if times:
            self.result.emit({'summary':True, 'avg':sum(times)/len(times), 'min':min(times), 'max':max(times)})
        self.finished.emit()