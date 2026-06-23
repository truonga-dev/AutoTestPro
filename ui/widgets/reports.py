# ui/widgets/reports.py
"""Widget quản lý báo cáo"""

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from ..styles.theme import AppTheme
import json, os
from datetime import datetime
from pathlib import Path

class ReportsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_reports()
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16,16,16,16)
        title = QLabel("📊 Reports")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {AppTheme.PRIMARY};")
        layout.addWidget(title)
        # Filter
        filter_layout = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search...")
        self.search.textChanged.connect(self.filter)
        filter_layout.addWidget(self.search)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["All", "Security", "Web Test", "Performance"])
        self.type_combo.currentTextChanged.connect(self.filter)
        filter_layout.addWidget(self.type_combo)
        layout.addLayout(filter_layout)
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["File", "Type", "Date", "Size"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.cellDoubleClicked.connect(self.open_report)
        layout.addWidget(self.table)
        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_refresh = QPushButton("↻ Refresh")
        self.btn_refresh.clicked.connect(self.load_reports)
        btn_layout.addWidget(self.btn_refresh)
        self.btn_delete = QPushButton("🗑 Delete")
        self.btn_delete.setObjectName("dangerBtn")
        self.btn_delete.clicked.connect(self.delete_report)
        btn_layout.addWidget(self.btn_delete)
        layout.addLayout(btn_layout)
        self.all_reports = []
    def load_reports(self):
        self.all_reports.clear()
        reports_dir = Path("reports")
        if reports_dir.exists():
            for f in reports_dir.glob("*.json"):
                stat = f.stat()
                rtype = "Security" if "security" in f.name else "Web Test" if "web" in f.name else "Performance" if "perf" in f.name else "Other"
                self.all_reports.append({'path':str(f), 'name':f.name, 'type':rtype, 'date':datetime.fromtimestamp(stat.st_mtime), 'size':stat.st_size})
        self.filter()
    def filter(self):
        text = self.search.text().lower()
        rtype = self.type_combo.currentText()
        filtered = [r for r in self.all_reports if (text in r['name'].lower() or text in r['type'].lower()) and (rtype=="All" or r['type']==rtype)]
        self.table.setRowCount(len(filtered))
        for i, r in enumerate(filtered):
            self.table.setItem(i,0,QTableWidgetItem(r['name']))
            self.table.setItem(i,1,QTableWidgetItem(r['type']))
            self.table.setItem(i,2,QTableWidgetItem(r['date'].strftime("%d/%m/%Y %H:%M")))
            self.table.setItem(i,3,QTableWidgetItem(f"{r['size']/1024:.1f} KB"))
    def open_report(self, row, col):
        path = self.all_reports[row]['path'] if row < len(self.all_reports) else None
        if path: os.startfile(path)
    def delete_report(self):
        row = self.table.currentRow()
        if row>=0:
            path = self.all_reports[row]['path']
            os.remove(path)
            self.load_reports()