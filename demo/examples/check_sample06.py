from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import Cashier, CheckType, MeasureOfQuantity, SignCalculationObject, SignMethodCalculation, TaxSystem


class CheckSample06(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Возврат расхода"
    SortOrder = 4
    ConnectorMethod = "PrintCheck"

    def PostCheckSample06(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # NewCheck — очищает предыдущий чек и задаёт тип операции, систему налогообложения
        # CheckType.PurchaseReturn задаёт чеку тип операции «возврат расхода».
        # TaxSystem.Osn задаёт чеку систему налогообложения ОСН (общая).
        kkm.NewRequest()
        kkm.PaymentType = CheckType.PurchaseReturn
        kkm.TaxVariant = TaxSystem.ОСН
        # Добавляем позицию в чек (отмена выплаты по чеку «покупка»):
        line1 = add_position(
            kkm,
            "Вода 1л.",
            Decimal("1"),
            Decimal("50"),
            Decimal("50.0"),
            "none",  # без НДС
            SignCalculationObject.Goods,  # предмет расчёта — товар
            SignMethodCalculation.FullPayment,  # способ расчёта — полный расчёт
            MeasureOfQuantity.Piece,
        )  # мера — штуки
        line1.TaxSum = Decimal("0")  # сумма НДС по строке
        kkm.Payments.Cash = Decimal(50)  # сумма наличными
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
