from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckType,
    CorrectionData,
    CorrectionTypes,
    MeasureOfQuantity,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
)


class PrintCheckCorrection120Async(Sample):
    GroupPath = "Работа с ККМ|Корректировочные чеки|Корректировки ФФД 1.2"
    Title = "Асинхронная печать коррекции 1.2"
    ConnectorMethod = "PrintCheckCorrection120Async"

    def PostPrintCheckCorrection120Async(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # NewCheck — очищает предыдущий чек и задаёт тип операции, систему налогообложения
        # CheckType.CorrectionSale задаёт чеку тип операции «коррекция прихода».
        # TaxSystem.Osn задаёт чеку систему налогообложения ОСН (общая).
        kkm.NewRequest()
        kkm.PaymentType = CheckType.CorrectionSale
        kkm.TaxVariant = TaxSystem.ОСН

        # Основание коррекции для ФФД 1.2:
        kkm.CorrectionData = CorrectionData()
        kkm.CorrectionData.Type = (
            CorrectionTypes.Самостоятельно
        )  # самостоятельно (без предписания ФНС); ByPrescription — по предписанию
        kkm.CorrectionData.Date = datetime(2026, 10, 11)  # дата корректируемого расчёта
        kkm.CorrectionData.Number = "0"  # номер предписания; «0» — без предписания ФНС
        kkm.CorrectionData.Description = "Коррекция выручки"  # содержание основания

        add_position(
            kkm,
            "Коррекция",
            1,
            120,
            120,
            "none",  # без НДС
            SignCalculationObject.Goods,  # предмет расчёта — товар
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Piece,
        )  # штуки

        kkm.Payments.Cash = Decimal(120)  # сумма наличными
        kkm.PrintCheckCorrection120Async()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
