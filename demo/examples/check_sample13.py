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


class CheckSample13(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Агент в позиции"
    SortOrder = 23
    ConnectorMethod = "PrintCheck"

    def PostCheckSample13(self) -> DemoConnector:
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
        # Добавляем позицию в чек (агент и поставщик задаются ниже по строке, не в заголовке):
        line1 = add_position(
            kkm,
            "Вода 1л.",
            Decimal("1"),
            Decimal("65"),
            Decimal("65"),
            "none",  # без НДС
            SignCalculationObject.Goods,  # предмет расчёта — товар
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Piece,
        )  # штуки
        # Агент в позиции (реквизиты агента по строке, не в заголовке чека):
        line1.AgentSign = AgentType.Agent  # признак агента по строке
        line1.Agent = Agent()
        line1.Agent.PayingAgentOperation = "Приём платежей"  # наименование операции агента
        line1.Agent.PayingAgentPhone = ["+79001234567"]  # телефон платёжного агента
        line1.Agent.ReceivePaymentsOperatorPhone = ["+79001234567"]  # телефон оператора по приёму платежей
        # Поставщик в позиции
        line1.Vendor = Vendor()
        line1.Vendor.Name = "ООО Ромашка"  # наименование поставщика
        line1.Vendor.Phones = ["+79001234567"]  # телефон поставщика
        line1.Vendor.Vatin = "7701234560"  # ИНН поставщика
        kkm.Payments.Cash = Decimal("65")  # сумма наличными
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
