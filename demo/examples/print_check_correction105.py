from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field
from rbsoftskkm import Cashier, CheckType, Correction105Taxes, CorrectionData, CorrectionTypes, TaxSystem


class PrintCheckCorrection105(Sample):
    GroupPath = "Работа с ККМ|Корректировочные чеки|Корректировки ФФД 1.0.5"
    Title = "Печать чека коррекции 1.0.5"
    DocumentIdOptional = True
    ConnectorMethod = "PrintCheckCorrection105"

    def PostPrintCheckCorrection105(self) -> DemoConnector:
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

        # Id документа для повторной печати (необязательно, задаётся после NewCheck): если чек
        # с таким DocId уже есть, сервер новый не создаст, а напечатает его повторно.
        if self.documentId:
            # Идентификатор документа (DocId) — изпрошлого вызова:
            kkm.DocumentId = self.documentId

        # Основание коррекции (теги 1173–1177 ФФД 1.0.5):
        kkm.CorrectionData = CorrectionData()
        kkm.CorrectionData.Type = (
            CorrectionTypes.Самостоятельно
        )  # самостоятельно (без предписания ФНС); ByPrescription — по предписанию
        kkm.CorrectionData.Date = datetime(2026, 10, 11, 15, 30, 0)  # дата совершения корректируемого расчёта
        kkm.CorrectionData.Number = "0"  # номер предписания налогового органа; «0» — без предписания
        kkm.AdditionalAttribute = "2474536032"

        kkm.Payments.Cash = Decimal(100)  # сумма наличными (итог коррекции)

        # Сумма НДС по ставке 20%. Остальные ставки: SumTaxNone, SumTax0, SumTax5, SumTax105,
        # SumTax7, SumTax107, SumTax10, SumTax110, SumTax18, SumTax118, SumTax120, SumTax22, SumTax122.
        # Позиции в чек коррекции ФФД 1.0.5 не передаются.
        kkm.Correction105Taxes = Correction105Taxes()
        kkm.Correction105Taxes.SumTax20 = Decimal("16.67")

        # Печатаем чек коррекции:
        kkm.PrintCheckCorrection105()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Время операции: {response_field(kkm, 'ServerTime')}")
            self._write(f"Адрес сайта уполномоченного органа(ФНС) в сети «Интернет»: {response_field(kkm, 'FnFnsUrl')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Дата и время документа по часам ФН: {response_field(kkm, 'FiscalDatetime')}")
            self._write(f"ФП чека: {response_field(kkm, 'FiscalSign')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
