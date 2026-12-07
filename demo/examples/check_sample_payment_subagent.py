from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Agent,
    AgentType,
    Cashier,
    CheckType,
    MeasureOfQuantity,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
    Vendor,
)


class CheckSamplePaymentSubagent(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Платёжный субагент"
    SortOrder = 19
    ConnectorMethod = "PrintCheck"

    def PostCheckSamplePaymentSubagent(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        kkm.NewRequest()
        kkm.PaymentType = CheckType.Sale
        kkm.TaxVariant = TaxSystem.ОСН

        # 3 — платёжный субагент; признак на весь чек
        kkm.AgentSign = AgentType.PaymentSubagent
        kkm.Vendor = Vendor()
        kkm.Vendor.Name = "ООО Ромашка"
        kkm.Vendor.Phones = ["+79001234567"]
        kkm.Vendor.Vatin = "7701234560"
        kkm.Agent = Agent()
        kkm.Agent.PayingAgentOperation = "Приём платежей"
        kkm.Agent.PayingAgentPhone = ["+79001234567"]
        kkm.Agent.ReceivePaymentsOperatorPhone = ["+79001234567"]

        add_position(
            kkm,
            "Вода 1л.",
            Decimal("1"),
            Decimal("62"),
            Decimal("62"),
            "none",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        kkm.Payments.Cash = Decimal("62")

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
