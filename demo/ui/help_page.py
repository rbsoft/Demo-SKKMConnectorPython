"""Просмотр встроенной справки в главном окне."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QImage, QPixmap, QResizeEvent, QTextCursor, QTextDocument, QTextFormat
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget


class HelpContent(QTextBrowser):
    def fit_images(self) -> None:
        document = self.document()
        max_width = max(1, self.viewport().width() - 2 * document.documentMargin())
        cursor = QTextCursor(document)
        cursor.beginEditBlock()
        resized = False
        block = document.firstBlock()
        while block.isValid():
            block_width = max(1, max_width - block.blockFormat().indent() * document.indentWidth())
            fragment_iterator = block.begin()
            while not fragment_iterator.atEnd():
                fragment = fragment_iterator.fragment()
                fragment_iterator += 1
                char_format = fragment.charFormat()
                if not char_format.isImageFormat():
                    continue
                image_format = char_format.toImageFormat()
                image = document.resource(QTextDocument.ResourceType.ImageResource, QUrl(image_format.name()))
                if not isinstance(image, (QImage, QPixmap)) or image.isNull():
                    continue
                width = min(image.width(), block_width)
                if image_format.width() == width:
                    continue
                image_format.setWidth(width)
                image_format.setHeight(image.height() * width / image.width())
                cursor.setPosition(fragment.position())
                cursor.setPosition(fragment.position() + fragment.length(), QTextCursor.MoveMode.KeepAnchor)
                cursor.setCharFormat(image_format)
                resized = True
            block = block.next()
        cursor.endEditBlock()
        if resized:
            # Изменение высоты картинок сдвигает последующие блоки текста.
            document.markContentsDirty(0, document.characterCount())

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self.fit_images()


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

        content = HelpContent()
        content.setOpenLinks(False)
        content.setOpenExternalLinks(False)
        content.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        content.document().setDocumentMargin(20)
        content.document().setBaseUrl(QUrl.fromLocalFile(str(path.resolve())))
        try:
            content.setMarkdown(path.read_text(encoding="utf-8"))
            self._space_sections(content)
            content.fit_images()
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
