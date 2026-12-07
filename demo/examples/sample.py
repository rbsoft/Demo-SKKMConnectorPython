"""Базовый класс примера: параметры подключения из левой панели."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from demo.connector import DemoConnector
from rbsoftskkm import (
    KmConfirmationType,
    MarkingPlannedStatus,
    MeasureOfQuantity,
)


class Sample:
    """Environment запроса (как переменные Bruno слева).

    Хост, порт и токен подставляются в сессию; касса и кассир — в тело запроса
    в коде примера.
    """

    #: Путь в дереве коллекции: разделы через «|».
    GroupPath = "Прочее"

    #: Заголовок запроса в дереве.
    Title = ""

    #: Порядок внутри группы. Меньше — выше.
    SortOrder = 1_000_000

    #: Примеру нужен Id документа из панели подключения.
    NeedDocumentId = False
    DocumentIdOptional = False
    NeedGuid = False
    GuidOptional = False
    ConnectorMethod = ""

    #: Сессия коннектора. Подставляется перед запуском примера.
    kkm: DemoConnector

    def __init__(self) -> None:
        #: Имя ККМ, {{SKKMDEVICE}}.
        self.deviceName = ""

        #: Имя кассира из панели подключения.
        self.cashierName = ""

        #: ИНН кассира из панели подключения.
        self.cashierVatin = ""

        #: Id документа (DocId). Тот же идентификатор в очереди называется taskId.
        self.documentId = ""

        #: Начало периода (from) из панели подключения.
        self.fromDate: datetime | None = None

        #: Конец периода (to) из панели подключения.
        self.toDate: datetime | None = None

        #: Путь к файлу картинки (BMP/PNG) из панели подключения.
        self.filePath = ""

        #: Имя пула ККТ.
        self.pool = ""

        #: Номер фискального документа.
        self.checkNumber = 0

        #: Сумма внесения или выемки.
        self.cashAmount = Decimal("0")

        #: Guid проверки кода маркировки.
        self.guid = ""

        #: Признак подтверждения кода маркировки.
        self.confirmationType = KmConfirmationType.Included

        #: Коды маркировки через запятую.
        self.codes = ""

        #: Номер смены; ноль означает, что параметр не задан.
        self.shiftNumber = 0

        #: Фильтр обработки; None означает, что параметр не задан.
        self.isProcessed: bool | None = None

        #: Код маркировки в Base64.
        self.markingCode = ""

        #: Количество товара с кодом маркировки.
        self.markingQuantity = Decimal("1")

        #: Мера количества предмета расчёта.
        self.measureOfQuantity = MeasureOfQuantity.Piece

        #: Числитель и знаменатель дробного количества.
        self.fractionalQuantityNumerator = 0
        self.fractionalQuantityDenominator = 0

        #: Планируемый статус товара при проверке маркировки.
        self.plannedStatus = MarkingPlannedStatus.Sold

        #: Управление отправкой результата проверки в ОИСМ.
        self.notSendToServer = False
        self.waitForResult = True
        self.output: list[str] = []

    def _write(self, text: str) -> None:
        self.output.append(text)
