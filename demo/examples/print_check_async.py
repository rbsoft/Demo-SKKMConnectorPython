from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckType,
    Customer,
    MeasureOfQuantity,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
)


class PrintCheckAsync(Sample):
    GroupPath = "Работа с ККМ|Печать чеков"
    Title = "Асинхронная печать чека"
    SortOrder = 1
    ConnectorMethod = "PrintCheckAsync"

    def PostPrintCheckAsync(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # NewCheck — очищает предыдущий чек и задаёт тип операции, систему налогообложения
        # CheckType.Sale задаёт чеку тип операции «приход».
        # TaxSystem.Envd задаёт чеку систему налогообложения ЕНВД.
        kkm.NewRequest()
        kkm.PaymentType = CheckType.Sale
        kkm.TaxVariant = TaxSystem.ЕНВД
        kkm.Electronically = False

        # Данные покупателя — для электронного чека и передачи в ОФД:
        kkm.Customer = Customer()
        kkm.Customer.Info = "ООО 'Рога и Копыта'"
        kkm.Customer.Vatin = "500100732259"  # ИНН покупателя
        kkm.Customer.Email = "kuznicov@mail.ru"  # e-mail для отправки чека

        # Первая позиция — услуга с НДС 0%:
        line1 = add_position(
            kkm,
            "Бутылка с водой 1л.",
            1,
            30,
            30,
            "0",  # ставка НДС 0%
            SignCalculationObject.Service,  # предмет расчёта — услуга
            SignMethodCalculation.FullPayment,
        )  # способ расчёта — полный расчёт
        line1.DiscountSum = Decimal(0)  # скидка уменьшает сумму строки; 0 — без скидки
        line1.Department = 1  # отдел (секция) на ККТ
        line1.TaxSum = Decimal(0)  # сумма НДС по строке
        # Вторая позиция — товар с НДС 20%, мера — штуки:
        line2 = add_position(
            kkm,
            "Бутылка с крышкой (пустая) 4л.",
            1,
            30,
            30,
            "20",  # ставка НДС 20%
            SignCalculationObject.Goods,  # предмет расчёта — товар
            SignMethodCalculation.FullPayment,  # способ расчёта — полный расчёт
            MeasureOfQuantity.Piece,
        )  # мера — штуки
        line2.DiscountSum = Decimal(0)  # скидка уменьшает сумму строки; 0 — без скидки
        line2.Department = 1  # отдел (секция) на ККТ
        line2.TaxSum = Decimal(5)  # сумма НДС по строке
        kkm.Payments.Cash = Decimal(30)  # сумма наличными
        kkm.PrintCheckAsync()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
