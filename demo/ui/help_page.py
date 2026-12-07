"""Просмотр встроенной справки в главном окне."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtGui import QTextCursor, QTextFormat
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget


class HelpPage(QWidget):
    back_requested = Signal()

    def __init__(self, path: Path) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        header = QFrame()
        header.setProperty("panel", True)
        toolbar = QHBoxLayout(header)
        toolbar.setContentsMargins(12, 8, 12, 8)
        title = QLabel("О программе")
        font = title.font()
        font.setBold(True)
        title.setFont(font)
        toolbar.addWidget(title, 1)

        back = QPushButton("Назад к примерам")
        back.clicked.connect(self.back_requested)
        toolbar.addWidget(back)
        layout.addWidget(header)

        content = QTextBrowser()
        content.setOpenLinks(False)
        content.setOpenExternalLinks(False)
        content.document().setDocumentMargin(20)
        try:
            content.setMarkdown(path.read_text(encoding="utf-8"))
            self._space_sections(content)
        except OSError:
            content.setPlainText("Не удалось загрузить встроенную справку.")
        layout.addWidget(content, 1)

    @staticmethod
    def _space_sections(content: QTextBrowser) -> None:
        block = content.document().firstBlock()
        while block.isValid():
            block_format = block.blockFormat()
            if block_format.headingLevel() > 1:
                block_format.setTopMargin(16)
                block_format.setBottomMargin(5)
            elif block.textList() is None and not block_format.hasProperty(QTextFormat.Property.BlockCodeLanguage):
                block_format.setBottomMargin(7)
            QTextCursor(block).setBlockFormat(block_format)
            block = block.next()
