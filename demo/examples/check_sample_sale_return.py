from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import Cashier, CheckType, MeasureOfQuantity, SignCalculationObject, SignMethodCalculation, TaxSystem


class CheckSampleSaleReturn(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Возврат прихода"
    SortOrder = 2
    ConnectorMethod = "PrintCheck"

    def PostCheckSampleSaleReturn(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # NewCheck — очищает предыдущий чек и задаёт тип операции, систему налогообложения
        # CheckType.SaleReturn — возврат прихода.
        # TaxSystem.Osn — ОСН (общая).
        kkm.NewRequest()
        kkm.PaymentType = CheckType.SaleReturn
        kkm.TaxVariant = TaxSystem.ОСН

        add_position(
            kkm,
            "Вода 1л.",
            Decimal("1"),
            Decimal("50"),
            Decimal("50"),
            "none",  # без НДС
            SignCalculationObject.Goods,  # товар
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Piece,
        )  # штуки

        kkm.Payments.Cash = Decimal("50")  # сумма наличными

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
