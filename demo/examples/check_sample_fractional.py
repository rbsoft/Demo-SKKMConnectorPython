from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckType,
    FractionalQuantity,
    Marking,
    MeasureOfQuantity,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
)


class CheckSampleFractional(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Дробная маркировка"
    SortOrder = 26
    ConnectorMethod = "PrintCheck"

    def PostCheckSampleFractional(self) -> DemoConnector:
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

        # Штучный маркированный товар: Quantity = 1 (упаковка с одним КМ),
        # частичная реализация — через FractionalQuantity (тег 1291), не через Quantity < 1.
        row = add_position(
            kkm,
            "Пачка сигарет",
            Decimal("1"),  # количество предмета расчёта — одна маркированная упаковка
            Decimal("900"),  # цена = МРЦ 900 ₽ из кода маркировки (тег 8005)
            Decimal("900"),
            "20",  # ставка НДС 20%
            SignCalculationObject.ТМ,  # признак предмета — товар с маркировкой с кодом (33)
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Piece,
        )  # мера — штуки
        # Дробное количество маркированного товара (тег 1291): 1 из 2 единиц в упаковке
        row.Fractional = FractionalQuantity()
        row.Fractional.Numerator = 1  # числитель (тег 1293) — сколько продаём
        row.Fractional.Denominator = 2  # знаменатель (тег 1294) — единиц в упаковке с этим КМ
        # Код марки в формате Base64
        row.Marking = Marking()
        row.Marking.Code = "MDEwNDYyOTMwODg3NzA0NDIxRHprY1l0Mh04MDA1MDkwMDAwHTkzZEdWeg=="

        kkm.Payments.Cash = Decimal("900")  # сумма наличными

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
