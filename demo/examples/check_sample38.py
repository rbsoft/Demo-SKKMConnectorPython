from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_electronic_payment, add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckType,
    ElectronicPaymentMethod,
    MeasureOfQuantity,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
)


class CheckSample38(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Безнал"
    SortOrder = 8
    ConnectorMethod = "PrintCheck"

    def PostCheckSample38(self) -> DemoConnector:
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
            Decimal("80"),
            Decimal("80"),
            "none",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )

        # Сумма, признак способа (0 — предоплата 100%), RRN, доп. сведения — как в 1С
        add_electronic_payment(
            kkm, Decimal("80"), ElectronicPaymentMethod.FullPrepayment, "RRN=123456789012", "Терминал №1, карта *1234"
        )

        kkm.Payments.ElectronicPayment = Decimal("80")  # сумма безнал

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
