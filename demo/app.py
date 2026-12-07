"""Тёмная тема демо-приложения: палитра и таблица стилей."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPalette, QPixmap
from PySide6.QtWidgets import QApplication

WINDOW_BACKGROUND = "#17171A"
PANEL_BACKGROUND = "#1E1E22"
EDITOR_BACKGROUND = "#1B1B1F"
HEADER_BACKGROUND = "#232327"
BORDER = "#2C2C32"
SECTION_TEXT = "#7E7E86"
PRIMARY_TEXT = "#E6E6EA"
EDITOR_TEXT = "#DCDCDC"
ACCENT = "#0078D4"
ACCENT_HOVER = "#1A86D9"
SELECTION = "#0F548C"

STATUS_OK = "#62C073"
STATUS_ERROR = "#E06C75"
STATUS_IDLE = "#7E7E86"

ICON_DIR = (Path(__file__).parent / "resources" / "icons").as_posix()

STYLE_SHEET = f"""
QWidget#mainWindow {{ background-color: {WINDOW_BACKGROUND}; }}
QWidget {{
    background-color: transparent;
    color: {PRIMARY_TEXT};
    font-size: 14px;
}}

QLabel[section="true"] {{
    color: {SECTION_TEXT};
    font-size: 11px;
    font-weight: 600;
}}

QFrame[panel="true"] {{
    background-color: {PANEL_BACKGROUND};
    border: 1px solid {BORDER};
    border-radius: 6px;
}}

QFrame[editorPanel="true"] {{
    background-color: {EDITOR_BACKGROUND};
    border: 1px solid {BORDER};
    border-radius: 6px;
}}

QFrame[header="true"] {{
    background-color: {HEADER_BACKGROUND};
    border: none;
    border-bottom: 1px solid {BORDER};
}}

QLineEdit {{
    background-color: {EDITOR_BACKGROUND};
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 0px 10px;
    selection-background-color: {SELECTION};
}}

QLineEdit:focus {{
    border: 1px solid #0078D4;
}}

QPlainTextEdit {{
    background-color: {EDITOR_BACKGROUND};
    color: {EDITOR_TEXT};
    border: none;
    padding: 12px 16px;
    selection-background-color: {SELECTION};
}}

QPlainTextEdit[input="true"] {{
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 4px 8px;
}}

QTextBrowser {{
    background-color: {EDITOR_BACKGROUND};
    border: 1px solid {BORDER};
    border-radius: 6px;
    selection-background-color: {SELECTION};
}}

QTreeWidget {{
    background-color: {EDITOR_BACKGROUND};
    border: 1px solid {BORDER};
    border-radius: 4px;
    outline: none;
}}

QTreeWidget::item {{
    padding: 0;
    border-radius: 3px;
}}

QTreeWidget::item:selected {{
    background-color: {SELECTION};
    color: {PRIMARY_TEXT};
}}

QTreeWidget::item:hover {{
    background-color: #25252B;
}}

QPushButton {{
    background-color: #2D2D32;
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 6px 18px;
}}

QPushButton:hover {{
    background-color: #36363C;
}}

QPushButton:disabled {{
    color: #5A5A62;
    background-color: #232328;
}}

QPushButton[accent="true"] {{
    background-color: {ACCENT};
    border: 1px solid {ACCENT};
    color: #FFFFFF;
    font-weight: 600;
}}

QPushButton[accent="true"]:hover {{
    background-color: {ACCENT_HOVER};
}}

QPushButton[accent="true"]:disabled {{
    background-color: #2C3A55;
    border-color: #2C3A55;
    color: #7F8A9C;
}}

QPushButton[iconButton="true"] {{
    padding: 0px;
    min-width: 26px;
    min-height: 26px;
    background-color: #2D2D32;
    border: 1px solid #38383E;
}}

QPushButton[iconButton="true"]:hover {{
    background-color: #36363C;
}}

QComboBox {{
    background-color: {EDITOR_BACKGROUND};
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 0px 10px;
    color: {PRIMARY_TEXT};
}}
QComboBox:hover, QLineEdit:hover {{ border-color: #45454D; }}
QComboBox:focus {{ border-color: {ACCENT}; }}
QComboBox QLineEdit {{ border: none; background: transparent; padding: 0; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox::down-arrow {{ image: url("{ICON_DIR}/chevron-down.svg"); width: 15px; height: 15px; }}
QComboBox QAbstractItemView {{
    background: #252529; color: {PRIMARY_TEXT};
    selection-background-color: {SELECTION};
    border: 1px solid #3D3D44; padding: 4px;
}}
QCheckBox {{ spacing: 8px; font-size: 13px; min-height: 28px; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid #5A5A64; border-radius: 4px; background: {EDITOR_BACKGROUND}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; image: url("{ICON_DIR}/check.svg"); }}
QScrollArea {{ background: transparent; border: none; }}
QSplitter::handle:hover {{ background: #3D3D46; }}
QTreeWidget::item:selected:hover {{ background: {SELECTION}; }}

QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background: #3A3A42;
    border-radius: 5px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: #4A4A54;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
    margin: 0;
}}

QScrollBar::handle:horizontal {{
    background: #3A3A42;
    border-radius: 5px;
    min-width: 24px;
}}

QScrollBar::add-line, QScrollBar::sub-line {{
    width: 0;
    height: 0;
}}

QScrollBar::add-page, QScrollBar::sub-page {{
    background: transparent;
}}

QSplitter::handle {{
    background-color: transparent;
}}

QToolTip {{
    background-color: #252526;
    color: #D4D4D4;
    border: 1px solid #454545;
    padding: 6px 8px;
}}
"""


def apply_theme(app: QApplication) -> None:
    """Тёмная палитра и стили: отдельная библиотека тем не нужна."""
    app.setStyle("Fusion")
    font = QFont("Segoe UI")
    font.setPixelSize(14)
    app.setFont(font)

    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(WINDOW_BACKGROUND))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(PRIMARY_TEXT))
    palette.setColor(QPalette.ColorRole.Base, QColor(EDITOR_BACKGROUND))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(PANEL_BACKGROUND))
    palette.setColor(QPalette.ColorRole.Text, QColor(PRIMARY_TEXT))
    palette.setColor(QPalette.ColorRole.Button, QColor(PANEL_BACKGROUND))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(PRIMARY_TEXT))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(SELECTION))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(PRIMARY_TEXT))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor("#252526"))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor("#D4D4D4"))
    app.setPalette(palette)
    app.setStyleSheet(STYLE_SHEET)


def symbol_icon(name: str, color: str = "#F0F0F4", size: int = 16) -> QIcon:
    """Контурные иконки панели."""
    from PySide6.QtSvg import QSvgRenderer

    paths = {
        "info": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5m0 3h.01"/>',
        "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V4H4v12h4"/>',
        "calendar": '<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M8 3v4m8-4v4M4 10h16"/>',
    }
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="1.85" stroke-linecap="round" '
        f'stroke-linejoin="round">{paths[name]}</svg>'
    ).encode()
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    QSvgRenderer(svg).render(painter)
    painter.end()
    return QIcon(pixmap)
