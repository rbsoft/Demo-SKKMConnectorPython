"""Необязательная дата с ручным вводом и календарём."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, QLocale, Signal
from PySide6.QtWidgets import QCalendarWidget, QHBoxLayout, QLineEdit, QMenu, QPushButton, QWidget, QWidgetAction

from demo.app import symbol_icon
from demo.connection_settings import DATE_FORMAT, parse_date


class DateField(QWidget):
    textChanged = Signal(str)

    def __init__(self, placeholder: str) -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        self.editor = QLineEdit()
        self.editor.setPlaceholderText(placeholder)
        self.editor.setFixedHeight(32)
        self.editor.setToolTip("Введите дату или оставьте поле пустым")
        self.editor.textChanged.connect(self.textChanged)
        layout.addWidget(self.editor, 1)

        calendar_button = QPushButton()
        calendar_button.setIcon(symbol_icon("calendar"))
        calendar_button.setProperty("iconButton", True)
        calendar_button.setToolTip("Выбрать дату")
        calendar_button.setFixedWidth(24)
        layout.addWidget(calendar_button)

        self.calendar = QCalendarWidget()
        self.calendar.setLocale(QLocale(QLocale.Language.Russian))
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.menu = QMenu(calendar_button)
        calendar_action = QWidgetAction(self.menu)
        calendar_action.setDefaultWidget(self.calendar)
        self.menu.addAction(calendar_action)
        self.calendar.clicked.connect(self._choose_date)
        self.calendar.activated.connect(self._choose_date)
        self.menu.aboutToShow.connect(self._select_current_date)
        calendar_button.setMenu(self.menu)

    def text(self) -> str:
        return self.editor.text()

    def date(self) -> QDate:
        try:
            value = parse_date(self.text(), "")
        except ValueError:
            value = None
        return QDate(value.year, value.month, value.day) if value else QDate()

    def _choose_date(self, value: QDate) -> None:
        self.editor.setText(date(value.year(), value.month(), value.day()).strftime(DATE_FORMAT))
        self.menu.close()

    def _select_current_date(self) -> None:
        value = self.date()
        self.calendar.setSelectedDate(value if value.isValid() else QDate.currentDate())
