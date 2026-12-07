from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import (
    Cashier,
    CheckTimeZone,
    CheckType,
    Customer,
    Industry,
    MeasureOfQuantity,
    OperationalAttribute,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
    UserAttribute,
)


class CheckSample39(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Онлайн оплата"
    SortOrder = 30
    ConnectorMethod = "PrintCheck"

    def PostCheckSample39(self) -> DemoConnector:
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

        # Шапка и подвал чека
        kkm.TextBefore = "Текст до товаров"
        kkm.TextAfter = "Текст после товаров"

        # Добавляем позицию в чек
        add_position(
            kkm,
            "Услуга",
            Decimal("1"),
            Decimal("250"),
            Decimal("250"),
            "20",  # ставка НДС 20%
            SignCalculationObject.Service,  # услуга
            SignMethodCalculation.FullPayment,  # полный расчёт
            MeasureOfQuantity.Piece,
        )  # штуки

        # Электронный чек и расчёт в сети Интернет
        kkm.Electronically = True
        kkm.OperationOnline = True

        # Данные о продаже
        kkm.SenderEmail = "ivanov@mail.ru"
        kkm.SaleAddress = "г. Москва, ул. Ленина, д. 1"
        kkm.SaleLocation = "https://shop.ru"

        # Часовой пояс (2 — МСК)
        kkm.TimeZone = CheckTimeZone.Msk

        # Доп. реквизит чека
        kkm.AdditionalAttribute = "6702704322"

        # Данные покупателя
        kkm.Customer = Customer()
        kkm.Customer.Info = "Иванов И. И."
        kkm.Customer.Vatin = "500100732259"
        kkm.Customer.Email = "ivanov@mail.ru"
        kkm.Customer.Phone = "+79001234567"
        kkm.Customer.DateOfBirth = "01.01.1990"
        kkm.Customer.Citizenship = "643"
        kkm.Customer.DocumentTypeCode = "21"
        kkm.Customer.DocumentData = "4509 123456"
        kkm.Customer.Address = "г. Москва, ул. Ленина, д. 1"

        # Дополнительный реквизит пользователя (тег 1086)
        kkm.UserAttribute = UserAttribute()
        kkm.UserAttribute.Name = "НомерЗаказа"
        kkm.UserAttribute.Value = "42"

        # Операционный реквизит чека (тег 1270)
        kkm.OperationalAttribute = OperationalAttribute()
        kkm.OperationalAttribute.DateTime = "03.07.2026"
        kkm.OperationalAttribute.OperationId = 1
        kkm.OperationalAttribute.OperationData = "Оплата по договору"

        # Отраслевой реквизит чека (теги 1262–1265)
        kkm.IndustryAttribute = Industry()
        kkm.IndustryAttribute.IdentifierFoiv = "030"
        kkm.IndustryAttribute.DocumentDate = "21.11.2023"
        kkm.IndustryAttribute.DocumentNumber = "1944"
        kkm.IndustryAttribute.AttributeValue = "UUID=8f3a9d1c-7e2b-4a5f-9c8d-1e2f3a4b5c6d&Time=1746530733410"

        kkm.Payments.Cash = Decimal("250")  # сумма наличными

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
