# ui/styles/theme.py
"""Professional theme for AutoTestPro"""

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
    GRADIENT_1 = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6366F1, stop:1 #06B6D4)"
    GRADIENT_2 = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #4F46E5, stop:1 #0891B2)"
    GRADIENT_SUCCESS = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #10B981, stop:1 #34D399)"
    GRADIENT_DANGER = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #EF4444, stop:1 #F87171)"

class AppStyles:
    MAIN = f"""
    QMainWindow {{ background-color: {AppTheme.BG_DARK}; }}
    QWidget {{ background-color: {AppTheme.BG_DARK}; color: {AppTheme.TEXT_PRIMARY}; font-family: 'Segoe UI', sans-serif; font-size: 12px; }}
    QPushButton {{ background: {AppTheme.GRADIENT_1}; color: white; border: none; padding: 8px 16px; border-radius: 6px; font-weight: 600; }}
    QPushButton:hover {{ background: {AppTheme.GRADIENT_2}; }}
    QPushButton:pressed {{ background: {AppTheme.PRIMARY_DARK}; }}
    QPushButton:disabled {{ background: {AppTheme.BG_LIGHT}; color: {AppTheme.TEXT_MUTED}; }}
    QPushButton#successBtn {{ background: {AppTheme.GRADIENT_SUCCESS}; }}
    QPushButton#dangerBtn {{ background: {AppTheme.GRADIENT_DANGER}; }}
    QPushButton#outlineBtn {{ background: transparent; border: 2px solid {AppTheme.PRIMARY}; color: {AppTheme.PRIMARY}; }}
    QPushButton#outlineBtn:hover {{ background: {AppTheme.PRIMARY}; color: white; }}
    QLineEdit, QTextEdit, QPlainTextEdit {{ background-color: {AppTheme.BG_MEDIUM}; color: {AppTheme.TEXT_PRIMARY}; border: 1px solid {AppTheme.BORDER}; border-radius: 6px; padding: 6px 10px; font-size: 12px; }}
    QLineEdit:focus, QTextEdit:focus {{ border-color: {AppTheme.PRIMARY}; }}
    QTabWidget::pane {{ border: none; background: {AppTheme.BG_DARK}; }}
    QTabBar::tab {{ background: {AppTheme.BG_MEDIUM}; color: {AppTheme.TEXT_SECONDARY}; padding: 10px 20px; margin-right: 2px; font-weight: 600; }}
    QTabBar::tab:selected {{ background: {AppTheme.PRIMARY}; color: white; }}
    QTabBar::tab:hover:!selected {{ background: {AppTheme.BG_LIGHT}; }}
    QTableWidget {{ background: {AppTheme.BG_MEDIUM}; border: none; border-radius: 8px; gridline-color: {AppTheme.BORDER}; }}
    QHeaderView::section {{ background: {AppTheme.BG_LIGHT}; color: {AppTheme.TEXT_PRIMARY}; padding: 8px; border: none; font-weight: bold; font-size: 11px; text-transform: uppercase; }}
    QTableWidget::item {{ padding: 6px; border-bottom: 1px solid {AppTheme.BORDER}; }}
    QProgressBar {{ border: none; border-radius: 4px; background: {AppTheme.BG_MEDIUM}; height: 16px; text-align: center; font-size: 10px; }}
    QProgressBar::chunk {{ background: {AppTheme.GRADIENT_1}; border-radius: 4px; }}
    QComboBox {{ background: {AppTheme.BG_MEDIUM}; color: {AppTheme.TEXT_PRIMARY}; border: 1px solid {AppTheme.BORDER}; border-radius: 6px; padding: 6px 10px; }}
    QComboBox:hover {{ border-color: {AppTheme.PRIMARY}; }}
    QCheckBox {{ spacing: 8px; color: {AppTheme.TEXT_SECONDARY}; }}
    QCheckBox::indicator {{ width: 18px; height: 18px; border-radius: 4px; border: 2px solid {AppTheme.BORDER}; background: {AppTheme.BG_MEDIUM}; }}
    QCheckBox::indicator:checked {{ background: {AppTheme.PRIMARY}; border-color: {AppTheme.PRIMARY}; }}
    QGroupBox {{ border: 1px solid {AppTheme.BORDER}; border-radius: 8px; margin-top: 12px; padding-top: 16px; font-weight: bold; }}
    QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 6px; color: {AppTheme.PRIMARY}; }}
    QMenuBar {{ background: {AppTheme.BG_MEDIUM}; border-bottom: 1px solid {AppTheme.BORDER}; }}
    QMenuBar::item:selected {{ background: {AppTheme.PRIMARY}; }}
    QMenu {{ background: {AppTheme.BG_MEDIUM}; border: 1px solid {AppTheme.BORDER}; border-radius: 6px; padding: 4px; }}
    QMenu::item:selected {{ background: {AppTheme.PRIMARY}; }}
    QToolBar {{ background: {AppTheme.BG_MEDIUM}; border-bottom: 1px solid {AppTheme.BORDER}; padding: 4px; spacing: 4px; }}
    QToolButton {{ color: {AppTheme.TEXT_SECONDARY}; padding: 6px 12px; border-radius: 6px; font-weight: 600; }}
    QToolButton:hover {{ background: {AppTheme.BG_LIGHT}; color: {AppTheme.TEXT_PRIMARY}; }}
    QStatusBar {{ background: {AppTheme.BG_MEDIUM}; color: {AppTheme.TEXT_SECONDARY}; border-top: 1px solid {AppTheme.BORDER}; font-size: 11px; }}
    QScrollBar:vertical {{ background: {AppTheme.BG_DARK}; width: 8px; }}
    QScrollBar::handle:vertical {{ background: {AppTheme.BG_LIGHT}; border-radius: 4px; min-height: 20px; }}
    QScrollBar::handle:vertical:hover {{ background: {AppTheme.PRIMARY}; }}
    QScrollBar:horizontal {{ height: 8px; }}
    QScrollBar::handle:horizontal {{ background: {AppTheme.BG_LIGHT}; border-radius: 4px; }}
    QSplitter::handle {{ background: {AppTheme.BORDER}; width: 2px; }}
    QToolTip {{ background: {AppTheme.BG_LIGHT}; color: {AppTheme.TEXT_PRIMARY}; border: 1px solid {AppTheme.BORDER}; border-radius: 4px; padding: 4px 8px; }}
    """