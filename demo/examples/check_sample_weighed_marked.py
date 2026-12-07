from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckType,
    Marking,
    MeasureOfQuantity,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
)


class CheckSampleWeighedMarked(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Сыр по весу"
    SortOrder = 25
    ConnectorMethod = "PrintCheck"

    def PostCheckSampleWeighedMarked(self) -> DemoConnector:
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

        # Весовой маркированный товар: Quantity в кг, мера — килограмм (тег 2108 = 11).
        # FractionalQuantity не нужен — частичное выбытие штучной упаковки здесь не применяется.
        row = add_position(
            kkm,
            "Сыр",
            Decimal("0.353"),  # количество — 0,353 кг (тег 1023)
            Decimal("900"),  # цена за кг = МРЦ 900 ₽ из кода маркировки (тег 8005)
            Decimal("317.7"),
            "0",  # ставка НДС 0%
            SignCalculationObject.ТМ,  # товар с маркировкой с кодом (33)
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Kilogram,
        )  # мера — килограмм
        # Код марки в формате Base64
        row.Marking = Marking()
        row.Marking.Code = "MDEwNDYxMDEzNjI4MDU3MTIxJTc5OERNJR04MDA1MDkwMDAwHTkzZEdWeg=="

        kkm.Payments.Cash = Decimal("317.7")  # сумма наличными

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
