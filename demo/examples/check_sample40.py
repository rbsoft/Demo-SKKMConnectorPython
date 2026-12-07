from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_barcode, add_position
from demo.response_text import response_field
from rbsoftskkm import Cashier, CheckType, MeasureOfQuantity, SignCalculationObject, SignMethodCalculation, TaxSystem


class CheckSample40(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Штрихкоды"
    SortOrder = 29
    ConnectorMethod = "PrintCheck"

    def PostCheckSample40(self) -> DemoConnector:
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
            Decimal("1"),
            Decimal("1"),
            "0",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )

        add_barcode(kkm, "QR", "aHR0cHM6Ly9zaG9wLnJ1L2NoZWNr", "center")
        add_barcode(kkm, "EAN13", "4601234567890", "center")
        add_barcode(kkm, "EAN8", "46012346", "center")
        add_barcode(kkm, "CODE128", "ABC-12345", "center")
        add_barcode(kkm, "CODE39", "CODE39-TEST", "center")
        add_barcode(kkm, "CODE93", "CODE93", "center")
        add_barcode(kkm, "PDF417", "pdf417-payload", "center")
        add_barcode(kkm, "UPCA", "012345678905", "center")
        add_barcode(kkm, "UPCE", "01234565", "center")
        add_barcode(kkm, "ITF", "1234567890", "center")
        add_barcode(kkm, "CODABAR", "A123456A", "center")
        add_barcode(kkm, "CODE32", "01234567", "center")

        kkm.Payments.Cash = Decimal("1")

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
