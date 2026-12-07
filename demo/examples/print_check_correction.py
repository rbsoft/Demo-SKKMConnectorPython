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


class PrintCheckCorrection(Sample):
    GroupPath = "Работа с ККМ|Корректировочные чеки|Корректировки ФФД 1.2"
    Title = "Коррекция прихода 1.2"
    ConnectorMethod = "PrintCheckCorrection120"

    def PostPrintCheckCorrection120(self) -> DemoConnector:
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

        # Основание коррекции для ФФД 1.2 (позиции в чеке обязательны):
        kkm.CorrectionData = CorrectionData()
        kkm.CorrectionData.Type = (
            CorrectionTypes.Самостоятельно
        )  # самостоятельно (без предписания ФНС); ByPrescription — по предписанию
        kkm.CorrectionData.Date = datetime(2026, 10, 11)  # дата корректируемого расчёта
        kkm.CorrectionData.Number = "0"  # номер предписания
        kkm.CorrectionData.Description = "Коррекция выручки"  # содержание основания (текст для ФН)

        # Позиция чека коррекции — передаётся в ОФД вместе с суммой оплаты:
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

        # Печатаем чек коррекции:
        kkm.PrintCheckCorrection120()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Время операции: {response_field(kkm, 'ServerTime')}")
            self._write(
                f"Адрес сайта уполномоченного органа (ФНС) в сети «Интернет»: {response_field(kkm, 'FnFnsUrl')}"
            )
            self._write(f"Серийный номер фискального накопителя: {response_field(kkm, 'FnSerialNumber')}")
            self._write(f"Регистрационный номер ККТ: {response_field(kkm, 'RnNumber')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Дата и время документа по часам ФН: {response_field(kkm, 'FiscalDatetime')}")
            self._write(f"ФП чека: {response_field(kkm, 'FiscalSign')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
