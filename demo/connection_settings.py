"""Значения формы подключения и проверка параметров выбранного запроса."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

from rbsoftskkm import KmConfirmationType, MarkingPlannedStatus, MeasureOfQuantity

DATE_FORMAT = "%d.%m.%Y"


@dataclass
class ConnectionSettings:
    Address: str = "localhost"
    Token: str = ""
    Device: str = ""
    Cashier: str = ""
    CashierVatin: str = ""
    DocumentId: str = ""
    FilePath: str = ""
    Pool: str = ""
    CheckNumberText: str = ""
    CashAmountText: str = ""
    Guid: str = ""
    ConfirmationType: KmConfirmationType = KmConfirmationType.Included
    Codes: str = ""
    ShiftNumberText: str = ""
    IsProcessed: bool | None = None
    FromText: str = ""
    ToText: str = ""
    MarkingCode: str = ""
    MarkingQuantityText: str = "1"
    MeasureOfQuantity: MeasureOfQuantity = MeasureOfQuantity.Piece
    FractionalQuantityNumeratorText: str = ""
    FractionalQuantityDenominatorText: str = ""
    PlannedStatus: MarkingPlannedStatus = MarkingPlannedStatus.Sold
    NotSendToServer: bool = False
    WaitForResult: bool = True

    From: datetime | None = None
    To: datetime | None = None
    CheckNumber: int = 0
    ShiftNumber: int = 0
    CashAmount: Decimal = Decimal("0")
    MarkingQuantity: Decimal = Decimal("1")
    FractionalQuantityNumerator: int = 0
    FractionalQuantityDenominator: int = 0

    def server_address(self) -> tuple[str, int, bool]:
        address = self.Address.strip()
        try:
            url = urlsplit(address if "://" in address else "//" + address)
            host = url.hostname or ""
            port = 4398 if url.port is None else url.port
        except ValueError as error:
            raise ValueError("Укажите корректный адрес Сервера ККМ (хост:порт).") from error
        if (
            not host
            or any(ch.isspace() for ch in address)
            or not 1 <= port <= 65535
            or url.scheme not in {"", "http", "https"}
            or url.path not in {"", "/"}
            or url.username is not None
            or url.query
            or url.fragment
        ):
            raise ValueError("Укажите корректный адрес Сервера ККМ (хост:порт).")
        if ":" in host:
            host = f"[{host}]"
        return host, port, url.scheme == "https"

    def try_read(self, need_document_id: bool, fields: set[str], guid_optional: bool = False) -> str:
        """Возвращает сообщение об ошибке или пустую строку."""
        try:
            self.server_address()
            self.read_parameters(need_document_id, fields, guid_optional)
        except ValueError as error:
            return str(error)
        return ""

    def read_parameters(self, need_document_id: bool, fields: set[str], guid_optional: bool) -> None:
        if need_document_id and not self.DocumentId.strip():
            raise ValueError("Укажите Id документа.")
        if "filePath" in fields and not self.FilePath.strip():
            raise ValueError("Укажите путь к файлу картинки (BMP/PNG).")
        if "pool" in fields and not self.Pool.strip():
            raise ValueError("Укажите имя пула.")
        if "guid" in fields and not guid_optional and not self.Guid.strip():
            raise ValueError("Укажите Guid из проверки кода маркировки (RequestKM).")

        self.CheckNumber = self.ShiftNumber = 0
        self.FractionalQuantityNumerator = self.FractionalQuantityDenominator = 0
        self.CashAmount = Decimal(0)
        self.MarkingQuantity = Decimal(1)
        self.From = self.To = None

        if "checkNumber" in fields:
            self.CheckNumber = parse_number(
                self.CheckNumberText,
                1,
                "Укажите номер фискального документа — целое число больше 0.",
            )
        if "shiftNumber" in fields and self.ShiftNumberText.strip():
            self.ShiftNumber = parse_number(
                self.ShiftNumberText,
                1,
                "Номер смены — целое число больше 0 (или пусто).",
            )
        if "cashAmount" in fields and self.CashAmountText.strip():
            self.CashAmount = parse_decimal(self.CashAmountText, "Сумма должна быть числом, напр. 1000 или 150,50.")
        if "markingQuantity" in fields and self.MarkingQuantityText.strip():
            self.MarkingQuantity = parse_decimal(
                self.MarkingQuantityText,
                "Количество должно быть числом, напр. 1 или 0,5.",
            )
        if fields & {"fractionalQuantityNumerator", "fractionalQuantityDenominator"}:
            error = "Числитель и знаменатель дробного количества — целые числа от 0 (или пусто)."
            self.FractionalQuantityNumerator = parse_number(
                self.FractionalQuantityNumeratorText.strip() or "0", 0, error
            )
            self.FractionalQuantityDenominator = parse_number(
                self.FractionalQuantityDenominatorText.strip() or "0", 0, error
            )

        if fields & {"fromDate", "toDate"}:
            self.From = parse_date(self.FromText, "с")
            self.To = parse_date(self.ToText, "по")
            if self.From is not None and self.To is not None and self.From > self.To:
                raise ValueError("Дата «с» позже даты «по».")


def parse_number(text: str, minimum: int, message: str) -> int:
    try:
        value = int(text) if re.fullmatch(r"[+-]?[0-9]+", text.strip()) else -1
    except ValueError as error:
        raise ValueError(message) from error
    if not minimum <= value <= 2_147_483_647:
        raise ValueError(message)
    return value


def parse_decimal(text: str, message: str) -> Decimal:
    normalized = text.strip().replace(" ", "").replace(",", ".")
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", normalized):
        raise ValueError(message)
    try:
        return Decimal(normalized)
    except InvalidOperation as error:
        raise ValueError(message) from error


def parse_date(text: str, label: str) -> datetime | None:
    value = text.strip()
    if not value:
        return None
    for date_format in (DATE_FORMAT, "%Y-%m-%d"):
        try:
            return datetime.strptime(value, date_format)
        except ValueError:
            continue
    raise ValueError(f"Укажите дату «{label}» в формате дд.мм.гггг (или оставьте пустым).")
