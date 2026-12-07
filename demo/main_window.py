"""Главное окно демо: коллекция запросов, исходник примера и ответ сервера."""

from __future__ import annotations

import traceback
from pathlib import Path
from typing import cast

from PySide6.QtCore import (
    QDate,
    QEvent,
    QModelIndex,
    QObject,
    QPersistentModelIndex,
    QRunnable,
    QSize,
    Qt,
    QThreadPool,
    Signal,
)
from PySide6.QtGui import (
    QCloseEvent,
    QColor,
    QFont,
    QFontMetrics,
    QGuiApplication,
    QIcon,
    QMouseEvent,
    QPainter,
    QResizeEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSplitter,
    QStackedWidget,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QToolTip,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from demo import app as theme
from demo.connection_settings import ConnectionSettings
from demo.connector import DemoConnector
from demo.response_text import format_response
from demo.ui import doc_lookup, example_source
from demo.ui.date_field import DateField
from demo.ui.example_host import ExampleItem, ExampleRunner, ExampleTreeNode, build_tree
from demo.ui.help_page import HelpPage
from demo.ui.json_highlighter import JsonHighlighter
from demo.ui.python_highlighter import PythonHighlighter
from rbsoftskkm import KmConfirmationType, MarkingPlannedStatus, MeasureOfQuantity

ITEM_ROLE = Qt.ItemDataRole.UserRole
RESOURCES = Path(__file__).resolve().parent / "resources"
DEVICE_TIP = "Откройте список, чтобы получить ККТ с сервера"


class RequestDelegate(QStyledItemDelegate):
    """Имя метода и описание на отдельных строках дерева."""

    def sizeHint(self, option: QStyleOptionViewItem, index: QModelIndex | QPersistentModelIndex) -> QSize:
        return QSize(180, 40 if index.data(ITEM_ROLE) is not None else 28)

    def paint(
        self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex | QPersistentModelIndex
    ) -> None:
        example = index.data(ITEM_ROLE)
        if not isinstance(example, ExampleItem):
            super().paint(painter, option, index)
            return
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        opt.text = ""
        style = opt.widget.style() if opt.widget else QApplication.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, painter, opt.widget)
        painter.save()
        font = QFont(option.font)
        font.setPixelSize(14)
        painter.setFont(font)
        painter.setPen(QColor(theme.PRIMARY_TEXT))
        rect = option.rect.adjusted(6, 3, -8, 0)
        title = example.DisplayName + "()"
        painter.drawText(
            rect.x(), rect.y() + 15, QFontMetrics(font).elidedText(title, Qt.TextElideMode.ElideRight, rect.width())
        )
        font.setPixelSize(13)
        painter.setFont(font)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        painter.setPen(QColor("#BDD6EE" if selected else "#8E8E98"))
        painter.drawText(
            rect.x(),
            rect.y() + 31,
            QFontMetrics(font).elidedText(example.Title, Qt.TextElideMode.ElideRight, rect.width()),
        )
        painter.restore()


class DeviceComboBox(QComboBox):
    opened = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setFixedHeight(32)

    def showPopup(self) -> None:
        self.opened.emit()
        super().showPopup()

    def show_loaded_devices(self) -> None:
        super().showPopup()


class WorkerSignals(QObject):
    finished = Signal(object)


class ExampleWorker(QRunnable):
    """Запрос выполняется в рабочем потоке, интерфейс не подвисает."""

    def __init__(self, example: ExampleItem, session: DemoConnector) -> None:
        super().__init__()
        self.example = example
        self.session = session
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            with self.session:
                kkm = ExampleRunner.invoke(self.example)
                response = "\n".join(self.example.Instance.output).rstrip()
                if not self.example.Instance.ConnectorMethod:
                    response = format_response(kkm)
                guid = kkm.RequestKmGuid if kkm.ErrorCode == 0 else ""
                result = (response, kkm.ErrorCode, guid)
        except Exception:
            result = (traceback.format_exc(), -1, "")
        self.signals.finished.emit((self.example, *result))


class DeviceListWorker(QRunnable):
    """Загружает список ККТ, не блокируя окно демо."""

    def __init__(self, address: tuple[str, str], version: int) -> None:
        super().__init__()
        self.address = address
        self.version = version
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            settings = ConnectionSettings(Address=self.address[0], Token=self.address[1])
            with DemoConnector() as connector:
                connector.Host, connector.Port, connector.UseHttps = settings.server_address()
                connector.Token = settings.Token
                connector.GetDeviceList()
                if not connector.Ok:
                    raise RuntimeError(f"Код ошибки: {connector.ErrorCode} {connector.ErrorDescription}")
                names = [device.DeviceName for device in connector.Devices if device.DeviceName]
            result = (names, "")
        except Exception as error:
            result = ([], str(error))
        self.signals.finished.emit((self.version, self.address, *result))


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Демо SkkmConnector")
        self.setObjectName("mainWindow")
        self.setWindowIcon(QIcon(str(RESOURCES / "icons" / "skkmconnector.ico")))
        self.resize(1200, 740)
        self.setMinimumSize(880, 520)

        self._connection = ConnectionSettings()
        self._selected: ExampleItem | None = None
        self._results: dict[ExampleItem, tuple[str, str, str]] = {}
        self._session: DemoConnector | None = None
        self._current_source = ""
        self._last_tip: str | None = None
        self._device_version = 0
        self._pool = QThreadPool.globalInstance()

        self._build_ui()
        self._build_parameter_fields()
        self._load_examples()

    # ----------------------------------------------------------- интерфейс

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(6)
        splitter.addWidget(self._build_left_panel())
        self._content = QStackedWidget()
        self._examples_panel = self._build_right_panel()
        self._help_page: HelpPage | None = None
        self._content.addWidget(self._examples_panel)
        splitter.addWidget(self._content)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setChildrenCollapsible(False)
        splitter.setSizes([290, 900])
        root.addWidget(splitter)

    def _build_left_panel(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setMinimumWidth(230)
        sidebar.setMaximumWidth(440)
        outer = QVBoxLayout(sidebar)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(6)

        about = QFrame()
        about.setProperty("panel", True)
        about.setFixedHeight(40)
        about_layout = QHBoxLayout(about)
        about_layout.setContentsMargins(12, 5, 8, 5)
        about_layout.addWidget(section_label("О ПРОГРАММЕ"))
        about_layout.addStretch(1)
        help_button = QPushButton()
        help_button.setIcon(theme.symbol_icon("info"))
        help_button.setProperty("iconButton", True)
        help_button.setFixedSize(28, 28)
        help_button.setAccessibleName("О программе")
        help_button.setToolTip("Открыть встроенную справку")
        help_button.clicked.connect(self._show_about)
        about_layout.addWidget(help_button)
        outer.addWidget(about)

        panel = QFrame()
        panel.setProperty("panel", True)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        outer.addWidget(panel, 1)
        layout.addWidget(section_label("ПОДКЛЮЧЕНИЕ"))
        self._address = line_edit("Адрес сервера, напр. localhost:4398", "localhost")
        layout.addWidget(self._address)
        self._token = line_edit("Токен (api_key)")
        layout.addWidget(self._token)
        self._device = DeviceComboBox()
        self._device.setEditable(True)
        self._device.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self._device.setPlaceholderText("Имя ККТ")
        if device_editor := self._device.lineEdit():
            device_editor.setPlaceholderText("Имя ККТ")
        self._device.setToolTip(DEVICE_TIP)
        self._device.opened.connect(self._load_devices)
        self._address.textChanged.connect(self._device_connection_changed)
        self._token.textChanged.connect(self._device_connection_changed)
        layout.addWidget(self._device)

        self._cashier = line_edit("Кассир, напр. Иванов А.И.")
        self._cashier_vatin = line_edit("ИНН кассира")
        self._cashier_vatin.setFixedWidth(116)
        self._cashier_row = QWidget()
        self._cashier_row.setLayout(row(self._cashier, self._cashier_vatin))
        layout.addWidget(self._cashier_row)
        self._document_id = line_edit("Id документа (DocId / taskId)")
        layout.addWidget(self._document_id)
        self._from = DateField("С (необяз.)")
        self._to = DateField("По (необяз.)")
        self._from.textChanged.connect(self._limit_period)
        self._to.textChanged.connect(self._limit_period)
        self._limit_period()
        self._date_row = QWidget()
        self._date_row.setLayout(row(self._from, self._to))
        layout.addWidget(self._date_row)
        for widget in (self._cashier_row, self._document_id, self._date_row):
            widget.hide()

        self._parameters = QScrollArea()
        self._parameters.setWidgetResizable(True)
        self._parameters.setMaximumHeight(320)
        self._parameters.setFrameShape(QFrame.Shape.NoFrame)
        self._parameters_content = QWidget()
        self._parameters_layout = QVBoxLayout(self._parameters_content)
        self._parameters_layout.setContentsMargins(0, 0, 0, 0)
        self._parameters_layout.setSpacing(6)
        self._parameters_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._parameters.setWidget(self._parameters_content)
        self._parameters.hide()
        layout.addWidget(self._parameters)

        collection = section_label("КОЛЛЕКЦИЯ")
        collection.setContentsMargins(0, 4, 0, 0)
        layout.addWidget(collection)
        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setIndentation(16)
        self._tree.setUniformRowHeights(False)
        self._tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._tree.setVerticalScrollMode(QTreeWidget.ScrollMode.ScrollPerPixel)
        self._tree.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self._tree.setItemDelegate(RequestDelegate(self._tree))
        self._tree.currentItemChanged.connect(self._on_example_selected)
        self._tree.itemClicked.connect(self._on_example_selected)
        layout.addWidget(self._tree, 1)
        return sidebar

    def _build_right_panel(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        header = QFrame()
        header.setProperty("panel", True)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 8, 12, 8)
        header_layout.setSpacing(10)

        self._request_title = QLabel("Выберите запрос")
        title_font = QFont()
        title_font.setBold(True)
        self._request_title.setFont(title_font)
        header_layout.addWidget(self._request_title, 1)

        self._status = QLabel("")
        self._status.setMinimumWidth(48)
        self._status.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._status.setFont(title_font)
        header_layout.addWidget(self._status)

        self._run = QPushButton("Выполнить")
        self._run.setProperty("accent", True)
        self._run.clicked.connect(self._on_run)
        header_layout.addWidget(self._run)

        self._cancel = QPushButton("Отменить")
        self._cancel.setEnabled(False)
        self._cancel.clicked.connect(self._on_cancel)
        header_layout.addWidget(self._cancel)

        layout.addWidget(header)

        panels = QSplitter(Qt.Orientation.Horizontal)
        panels.setHandleWidth(6)

        self._source = editor()
        self._source_highlighter = PythonHighlighter(self._source.document())
        self._source.viewport().setMouseTracking(True)
        self._source.viewport().installEventFilter(self)

        self._copy = QPushButton()
        self._copy.setIcon(theme.symbol_icon("copy", "#C9C9CF", 15))
        self._copy.setProperty("iconButton", True)
        self._copy.setToolTip("Копировать")
        self._copy.clicked.connect(self._on_copy)

        panels.addWidget(editor_panel("ЗАПРОС", self._source, self._copy))

        self._response = editor()
        self._response_highlighter = JsonHighlighter(self._response.document())
        self._response.viewport().setMouseTracking(True)
        self._response.viewport().installEventFilter(self)
        panels.addWidget(editor_panel("ОТВЕТ", self._response))

        panels.setSizes([600, 600])
        layout.addWidget(panels, 1)
        return container

    # -------------------------------------------------------------- дерево

    def _load_examples(self) -> None:
        for node in build_tree():
            self._tree.addTopLevelItem(self._build_node(node))
        self._tree.expandAll()
        if extra := self._tree.topLevelItem(self._tree.topLevelItemCount() - 1):
            extra.setExpanded(False)

    def _build_parameter_fields(self) -> None:
        """Дополнительные поля, которые отображаются только для использующего их примера."""
        self._parameter_rows: dict[str, QWidget] = {}
        self._parameter_inputs: dict[str, QWidget] = {}

        def add_row(*inputs: tuple[str, QWidget]) -> None:
            line = QWidget()
            line.setLayout(row(*(widget for _, widget in inputs)))
            self._parameters_layout.addWidget(line)
            line.hide()
            for name, widget in inputs:
                self._parameter_rows[name] = line
                self._parameter_inputs[name] = widget

        self._file_path = line_edit("Картинка (BMP/PNG)")
        self._file_path.setReadOnly(True)
        browse = QPushButton("Обзор…")
        browse.clicked.connect(self._choose_file)
        file_row = QWidget()
        file_row.setLayout(row(self._file_path, browse))
        add_row(("filePath", file_row))

        add_row(("pool", line_edit("Имя пула (Pool)")))
        add_row(("checkNumber", line_edit("Номер ФД (CheckNumber), напр. 1")))
        add_row(("cashAmount", line_edit("Сумма (CashAmount), напр. 1000")))
        self._guid = line_edit("Guid из проверки КМ (RequestKM)")
        add_row(("guid", self._guid))

        self._confirmation_type = combo_box(
            [
                (KmConfirmationType.Included, "Включён в документ (Included)"),
                (KmConfirmationType.NotIncluded, "Не включён в документ (NotIncluded)"),
            ]
        )
        add_row(("confirmationType", self._confirmation_type))
        self._codes = QPlainTextEdit()
        self._codes.setPlaceholderText("Коды маркировки (Codes) — несколько через запятую")
        self._codes.setProperty("input", True)
        self._codes.setFixedHeight(64)
        add_row(("codes", self._codes))
        add_row(("shiftNumber", line_edit("Смена (необяз.), напр. 1")))

        self._is_processed = combo_box(
            [
                (None, "Обработка: не задано"),
                (True, "Обработка: успешные (true)"),
                (False, "Обработка: неуспешные (false)"),
            ]
        )
        add_row(("isProcessed", self._is_processed))
        add_row(("markingCode", line_edit("Код маркировки в Base64 (MarkingCode)")))
        measurement_labels = (
            "Штука",
            "Грамм",
            "Килограмм",
            "Тонна",
            "Сантиметр",
            "Дециметр",
            "Метр",
            "Кв. сантиметр",
            "Кв. дециметр",
            "Кв. метр",
            "Миллилитр",
            "Литр",
            "Куб. метр",
            "Киловатт-час",
            "Гигакалория",
            "Сутки",
            "Час",
            "Минута",
            "Секунда",
            "Килобайт",
            "Мегабайт",
            "Гигабайт",
            "Терабайт",
            "Иная единица",
        )
        self._measure = combo_box(
            [
                (value, f"{label} ({value.name})")
                for value, label in zip(MeasureOfQuantity, measurement_labels, strict=True)
            ]
        )
        add_row(("markingQuantity", line_edit("Количество (Quantity)", "1")), ("measureOfQuantity", self._measure))
        add_row(
            ("fractionalQuantityNumerator", line_edit("Числитель дроби")),
            ("fractionalQuantityDenominator", line_edit("Знаменатель дроби")),
        )
        self._planned_status = combo_box(
            [
                (MarkingPlannedStatus.Sold, "Реализован (Sold)"),
                (MarkingPlannedStatus.InSale, "Мерный товар в реализации (InSale)"),
                (MarkingPlannedStatus.Returned, "Возвращён (Returned)"),
                (MarkingPlannedStatus.PartiallyReturned, "Часть товара возвращена (PartiallyReturned)"),
                (MarkingPlannedStatus.Unchanged, "Статус не изменился (Unchanged)"),
                (MarkingPlannedStatus.NotSpecified, "Не задан (NotSpecified)"),
            ]
        )
        add_row(("plannedStatus", self._planned_status))
        for name, title, default in (
            ("notSendToServer", "Не отправлять в ОИСМ (NotSendToServer)", False),
            ("waitForResult", "Ждать ответа ОИСМ (WaitForResult)", True),
        ):
            checkbox = QCheckBox(title)
            checkbox.setChecked(default)
            add_row((name, checkbox))

    def _choose_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Выберите картинку", "", "Картинки (*.bmp *.png)")
        if path:
            self._file_path.setText(path)

    def _show_about(self) -> None:
        if self._help_page is None:
            self._help_page = HelpPage(RESOURCES / "help.md")
            self._help_page.back_requested.connect(self._show_examples)
            self._content.addWidget(self._help_page)
        self._hide_tip()
        self._content.setCurrentWidget(self._help_page)

    def _show_examples(self) -> None:
        self._content.setCurrentWidget(self._examples_panel)

    def _limit_period(self) -> None:
        start, end = self._from.date(), self._to.date()
        today = QDate.currentDate()
        self._from.calendar.setMaximumDate(min(today, end) if end.isValid() else today)
        self._to.calendar.setMinimumDate(start if start.isValid() else QDate(1, 1, 1))

    def _device_connection_changed(self) -> None:
        self._device_version += 1
        current = self._device.currentText()
        self._device.clear()
        self._device.setEditText(current)
        self._device.setToolTip(DEVICE_TIP)

    def _load_devices(self) -> None:
        self._device_version += 1
        address = (self._address.text().strip(), self._token.text().strip())
        worker = DeviceListWorker(address, self._device_version)
        worker.signals.finished.connect(self._devices_loaded)
        self._pool.start(worker)

    def _devices_loaded(self, result: tuple[int, tuple[str, str], list[str], str]) -> None:
        version, address, names, error = result
        if version != self._device_version or address != (self._address.text().strip(), self._token.text().strip()):
            return
        if error:
            self._device.setToolTip("Не удалось получить список ККТ: " + error)
            return
        if not names:
            self._device.setToolTip("На сервере нет зарегистрированных ККТ.")
        else:
            self._device.setToolTip(DEVICE_TIP)
        current = self._device.currentText()
        show_popup = not self._device.count() and bool(names) and self._device.hasFocus()
        self._device.clear()
        self._device.addItems(names)
        if current in names:
            self._device.setCurrentIndex(names.index(current))
        else:
            self._device.setCurrentIndex(-1)
            self._device.setEditText(current)
        if show_popup:
            self._device.show_loaded_devices()

    def _build_node(self, node: ExampleTreeNode) -> QTreeWidgetItem:
        if node.Item is not None:
            item = QTreeWidgetItem([node.Title])
            item.setData(0, ITEM_ROLE, node.Item)
            item.setToolTip(0, f"{node.Item.DisplayName}() — {node.Title}")
            return item

        folder = QTreeWidgetItem([node.Title])
        font = folder.font(0)
        font.setBold(True)
        folder.setFont(0, font)
        folder.setFlags(Qt.ItemFlag.ItemIsEnabled)
        for child in node.Children:
            folder.addChild(self._build_node(child))
        return folder

    def _on_example_selected(self, current: QTreeWidgetItem | None, _previous: object = None) -> None:
        if current is None:
            return
        example = current.data(0, ITEM_ROLE)
        if not isinstance(example, ExampleItem):
            return
        self._show_examples()
        if example is not self._selected:
            self._show_example(example)

    def _show_example(self, example: ExampleItem) -> None:
        self._selected = example
        fields = example.Fields
        visible_rows = {self._parameter_rows[name] for name in fields if name in self._parameter_rows}
        for line in set(self._parameter_rows.values()):
            line.setVisible(line in visible_rows)
        for name, widget in self._parameter_inputs.items():
            widget.setVisible(name in fields)
        self._cashier_row.setVisible(bool(fields & {"cashierName", "cashierVatin"}))
        self._document_id.setVisible("documentId" in fields)
        self._document_id.setPlaceholderText(
            "Id документа (DocId / taskId)" if example.NeedDocumentId else "Id документа для повторной печати (необяз.)"
        )
        self._guid.setPlaceholderText(
            "Guid (создаётся при RequestKM)" if example.Instance.GuidOptional else "Guid из проверки КМ (RequestKM)"
        )
        self._date_row.setVisible(bool(fields & {"fromDate", "toDate"}))
        self._parameters_layout.activate()
        self._parameter_height = sum(line.sizeHint().height() for line in visible_rows) + 6 * max(
            0, len(visible_rows) - 1
        )
        self._resize_parameter_area()
        self._parameters.setVisible(bool(visible_rows))
        self._current_source = example_source.read(example)
        self._request_title.setText(example.DisplayName + "()")
        self._copy.setToolTip("Копировать")
        self._source.setPlainText(self._current_source)
        self._hide_tip()
        self._show_result(*self._results.get(example, ("", "", theme.STATUS_IDLE)))

    # -------------------------------------------------------------- запуск

    def _on_run(self) -> None:
        if self._session is not None:
            return
        example = self._selected
        if example is None:
            self._set_status("Выберите пример", theme.STATUS_IDLE)
            return

        self._read_connection()
        error = self._connection.try_read(example.NeedDocumentId, example.Fields, example.Instance.GuidOptional)
        if error:
            self._set_result(example, error, "Проверьте подключение", theme.STATUS_IDLE)
            return

        self._session = DemoConnector()
        ExampleRunner.apply_connection(example.Instance, self._connection, self._session)
        self._run.setEnabled(False)
        self._cancel.setEnabled(True)
        self._set_result(example, "", "Выполняется…", theme.STATUS_IDLE)
        worker = ExampleWorker(example, self._session)
        worker.signals.finished.connect(self._on_finished)
        self._pool.start(worker)

    def _on_finished(self, result: tuple[ExampleItem, str, int, str]) -> None:
        example, response, error_code, guid = result
        if guid:
            self._guid.setText(guid)
        if error_code == -3:
            self._set_result(example, response, "Отменено", theme.STATUS_IDLE)
        elif error_code == 0:
            self._set_result(example, response, "OK", theme.STATUS_OK)
        else:
            self._set_result(example, response, "Error", theme.STATUS_ERROR)
        self._session = None
        self._run.setEnabled(True)
        self._cancel.setEnabled(False)

    def _set_result(self, example: ExampleItem, response: str, status: str, color: str) -> None:
        self._results[example] = (response, status, color)
        if example is self._selected:
            self._show_result(response, status, color)

    def _show_result(self, response: str, status: str, color: str) -> None:
        self._hide_tip()
        self._response.setPlainText(response)
        self._set_status(status, color)

    def _on_cancel(self) -> None:
        if self._session is not None:
            self._cancel.setEnabled(False)
            self._session.Cancel()

    def _on_copy(self) -> None:
        if not self._current_source:
            return
        clipboard = QGuiApplication.clipboard()
        clipboard.setText(self._current_source)
        self._copy.setToolTip("Скопировано")

    def _resize_parameter_area(self) -> None:
        self._parameters.setFixedHeight(min(getattr(self, "_parameter_height", 0), max(120, self.height() - 420)))

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if hasattr(self, "_parameters"):
            self._resize_parameter_area()

    def _read_connection(self) -> None:
        self._connection.Address = self._address.text()
        self._connection.Token = self._token.text()
        self._connection.Device = self._device.currentText()
        self._connection.Cashier = self._cashier.text()
        self._connection.CashierVatin = self._cashier_vatin.text()
        self._connection.DocumentId = self._document_id.text()
        self._connection.FromText = self._from.text()
        self._connection.ToText = self._to.text()
        self._connection.FilePath = self._file_path.text()
        self._connection.Pool = parameter_text(self._parameter_inputs["pool"])
        self._connection.CheckNumberText = parameter_text(self._parameter_inputs["checkNumber"])
        self._connection.CashAmountText = parameter_text(self._parameter_inputs["cashAmount"])
        self._connection.Guid = parameter_text(self._parameter_inputs["guid"])
        self._connection.ConfirmationType = self._confirmation_type.currentData()
        self._connection.Codes = self._codes.toPlainText()
        self._connection.ShiftNumberText = parameter_text(self._parameter_inputs["shiftNumber"])
        self._connection.IsProcessed = self._is_processed.currentData()
        self._connection.MarkingCode = parameter_text(self._parameter_inputs["markingCode"])
        self._connection.MarkingQuantityText = parameter_text(self._parameter_inputs["markingQuantity"])
        self._connection.MeasureOfQuantity = self._measure.currentData()
        self._connection.FractionalQuantityNumeratorText = parameter_text(
            self._parameter_inputs["fractionalQuantityNumerator"]
        )
        self._connection.FractionalQuantityDenominatorText = parameter_text(
            self._parameter_inputs["fractionalQuantityDenominator"]
        )
        self._connection.PlannedStatus = self._planned_status.currentData()
        self._connection.NotSendToServer = cast(QCheckBox, self._parameter_inputs["notSendToServer"]).isChecked()
        self._connection.WaitForResult = cast(QCheckBox, self._parameter_inputs["waitForResult"]).isChecked()

    def _set_status(self, text: str, color: str) -> None:
        self._status.setText(text)
        self._status.setStyleSheet(f"color: {color};")

    # ----------------------------------------------------------- подсказки

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802 - имя из Qt
        for editor in (getattr(self, "_source", None), getattr(self, "_response", None)):
            if editor is None or watched is not editor.viewport():
                continue
            if event.type() == QEvent.Type.MouseMove and isinstance(event, QMouseEvent):
                self._update_doc_tip(editor, event)
            elif event.type() == QEvent.Type.Leave:
                self._hide_tip()
            break
        return super().eventFilter(watched, event)

    def _hide_tip(self) -> None:
        self._last_tip = None
        QToolTip.hideText()

    def _update_doc_tip(self, editor: QPlainTextEdit, event: QMouseEvent) -> None:
        cursor = editor.cursorForPosition(event.position().toPoint())
        text = self._current_source if editor is self._source else editor.toPlainText()
        tip = doc_lookup.summary_at(text, cursor.position())
        if tip == self._last_tip:
            return
        self._last_tip = tip
        if tip is None:
            QToolTip.hideText()
            return
        QToolTip.showText(event.globalPosition().toPoint(), tip, editor)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - имя из Qt
        self._on_cancel()
        super().closeEvent(event)


# ---------------------------------------------------------------- виджеты


def section_label(text: str) -> QLabel:
    label = QLabel(text)
    label.setProperty("section", True)
    return label


def line_edit(placeholder: str, value: str = "") -> QLineEdit:
    field = QLineEdit()
    field.setPlaceholderText(placeholder)
    field.setText(value)
    field.setFixedHeight(32)
    field.setMinimumWidth(0)
    return field


def combo_box(options: list[tuple[object, str]]) -> QComboBox:
    field = QComboBox()
    field.setFixedHeight(32)
    field.setMinimumWidth(0)
    field.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    for value, label in options:
        field.addItem(label, value)
    return field


def parameter_text(widget: QWidget) -> str:
    return cast(QLineEdit, widget).text()


def row(*widgets: QWidget) -> QHBoxLayout:
    layout = QHBoxLayout()
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)
    for widget in widgets:
        layout.addWidget(widget)
    return layout


def editor() -> QPlainTextEdit:
    widget = QPlainTextEdit()
    widget.setReadOnly(True)
    widget.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
    font = QFont("Cascadia Code")
    font.setStyleHint(QFont.StyleHint.Monospace)
    font.setPixelSize(13)
    widget.setFont(font)
    return widget


def editor_panel(title: str, body: QWidget, *actions: QWidget) -> QWidget:
    panel = QFrame()
    panel.setProperty("editorPanel", True)
    layout = QVBoxLayout(panel)
    layout.setContentsMargins(1, 1, 1, 1)
    layout.setSpacing(0)

    header = QFrame()
    header.setProperty("header", True)
    header.setFixedHeight(38)
    header_layout = QHBoxLayout(header)
    header_layout.setContentsMargins(12, 0, 8, 0)
    header_layout.addWidget(section_label(title))
    header_layout.addStretch(1)
    for action in actions:
        header_layout.addWidget(action)

    layout.addWidget(header)
    layout.addWidget(body, 1)
    return panel
