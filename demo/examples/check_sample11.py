from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import Cashier, CheckType, MeasureOfQuantity, SignCalculationObject, SignMethodCalculation, TaxSystem


class CheckSample11(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Смешанная оплата"
    SortOrder = 9
    ConnectorMethod = "PrintCheck"

    def PostCheckSample11(self) -> DemoConnector:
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
        # Добавляем одну позицию — на неё ниже разнесены все виды оплаты.
        line1 = add_position(
            kkm,
            "Вода 1л.",
            Decimal("1"),
            Decimal("100"),
            Decimal("100.0"),
            "none",  # без НДС
            SignCalculationObject.Goods,  # предмет расчёта — товар
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Piece,
        )  # штуки
        line1.TaxSum = Decimal("0")  # сумма НДС по строке
        # Виды оплаты в одном чеке (сумма всех = сумме чека 100 ₽):
        kkm.Payments.Cash = Decimal("20")  # наличными
        kkm.Payments.ElectronicPayment = Decimal("20")  # безналичными
        kkm.Payments.AdvancePayment = Decimal("20")  # предоплатой (зачёт аванса)
        kkm.Payments.Credit = Decimal("20")  # постоплатой (в кредит)
        kkm.Payments.CashProvision = Decimal("20")  # встречным предоставлением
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
