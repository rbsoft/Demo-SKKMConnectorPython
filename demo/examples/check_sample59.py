from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckType,
    Industry,
    Marking,
    MeasureOfQuantity,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
)


class CheckSample59(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Маркировка + отраслевой"
    SortOrder = 27
    ConnectorMethod = "PrintCheck"

    def PostCheckSample59(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # NewCheck — очищает предыдущий чек и задаёт тип операции, систему налогообложения
        # CheckType.Sale задаёт чеку тип операции «приход».
        # TaxSystem.Osn задаёт чеку систему налогообложения ОСН (общая).
        kkm.NewRequest()
        kkm.PaymentType = CheckType.Sale
        kkm.TaxVariant = TaxSystem.ОСН

        # Пачка сигарет + отраслевой реквизит на позиции (не на чеке).
        row = add_position(
            kkm,
            "Пачка сигарет",
            Decimal("1"),
            Decimal("150"),
            Decimal("150"),
            "0",  # ставка НДС 0%
            SignCalculationObject.ТМ,  # признак предмета — товар с маркировкой с кодом (33)
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Piece,
        )  # мера — штуки
        # Код марки в формате Base64
        row.Marking = Marking()
        row.Marking.Code = "MDQ2MDE2NTMwMzU4MjlIO2RWKWJGQUNWVWRHVno="
        # Идентификатор ФОИВ (тег 1262)
        row.Industry = Industry()
        row.Industry.IdentifierFoiv = "030"
        # Дата документа-основания
        row.Industry.DocumentDate = "21.11.2023"
        # Номер документа-основания
        row.Industry.DocumentNumber = "1944"
        # Значение отраслевого реквизита (тег 1265)
        row.Industry.AttributeValue = "UUID=8f3a9d1c-7e2b-4a5f-9c8d-1e2f3a4b5c6d&Time=1746530733410"

        kkm.Payments.Cash = Decimal("150")  # сумма наличными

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
