from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_barcode, add_picture, add_position, add_separator, add_text, example_picture
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckType,
    LineStyle,
    MeasureOfQuantity,
    PictureAlignment,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
)


class CheckSample42(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Нефискальные строки"
    SortOrder = 28
    ConnectorMethod = "PrintCheck"

    def PostCheckSample42(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        kkm.NewRequest()
        kkm.PaymentType = CheckType.Sale
        kkm.TaxVariant = TaxSystem.ОСН

        add_position(
            kkm,
            "Вода 1л.",
            Decimal("1"),
            Decimal("33"),
            Decimal("33"),
            "0",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )

        # Текст, разделитель (4 — Double), QR, картинка — как в 1С
        add_text(kkm, "Подпись к позиции Вода 1л.", "Big", "left")
        add_separator(kkm, LineStyle.Double)
        add_barcode(kkm, "QR", "https://roga-i-kopyta.ru", "center")
        add_picture(kkm, example_picture("receipt-icon.png"), PictureAlignment.Center)

        kkm.Payments.Cash = Decimal("33")

        kkm.PrintCheck()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Время операции: {response_field(kkm, 'ServerTime')}")
            self._write(f"Адрес сайта уполномоченного органа(ФНС) в сети «Интернет»: {response_field(kkm, 'FnFnsUrl')}")
            self._write(f"Серийный номер фискального накопителя: {response_field(kkm, 'FnSerialNumber')}")
            self._write(f"Регистрационный номер ККТ: {response_field(kkm, 'RnNumber')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Дата и время документа по часам ФН: {response_field(kkm, 'FiscalDatetime')}")
            self._write(f"ФП чека: {response_field(kkm, 'FiscalSign')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
