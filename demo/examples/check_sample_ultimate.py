from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import (
    add_barcode,
    add_electronic_payment,
    add_picture,
    add_position,
    add_separator,
    add_text,
    example_picture,
)
from demo.response_text import response_field
from rbsoftskkm import (
    Agent,
    AgentType,
    Cashier,
    CheckTimeZone,
    CheckType,
    Customer,
    ElectronicPaymentMethod,
    FractionalQuantity,
    Industry,
    LineStyle,
    Marking,
    MeasureOfQuantity,
    OperationalAttribute,
    PictureAlignment,
    SignCalculationObject,
    SignMethodCalculation,
    TaxSystem,
    UserAttribute,
    Vendor,
)


class CheckSampleUltimate(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Комплексный чек"
    SortOrder = 31
    ConnectorMethod = "PrintCheck"

    def PostComplexCheck(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name="Иванов И. И.", Vatin="500100732259")
        # NewCheck — очищает предыдущий чек и задаёт тип операции, систему налогообложения
        # CheckType.Sale задаёт чеку тип операции «приход».
        # TaxSystem.Osn задаёт чеку систему налогообложения ОСН (общая).
        kkm.NewRequest()
        kkm.PaymentType = CheckType.Sale
        kkm.TaxVariant = TaxSystem.ОСН
        # Реквизиты чека: время, адрес расчётов, покупатель, агент, пользовательские и отраслевые теги.
        kkm.TimeZone = CheckTimeZone.MskPlus5  # часовой пояс адреса расчётов (тег 1011)
        kkm.SenderEmail = "ivanov@mail.ru"  # e-mail отправителя чека покупателю
        kkm.SaleAddress = "г. Москва, ул. Ленина, д. 1"  # адрес расчётов
        kkm.SaleLocation = "Торговый зал"  # место расчётов
        kkm.TextBefore = "Текст 1"  # текст до фискальной части (на ленте, не в ФН как позиция)
        kkm.TextAfter = "Текст 2"  # текст после фискальной части

        # Данные покупателя — для электронного чека и передачи в ОФД:
        kkm.Customer = Customer()
        kkm.Customer.Info = "ООО Ромашка"  # наименование покупателя
        kkm.Customer.Vatin = "7701234560"  # ИНН покупателя
        kkm.Customer.Email = "ivanov@mail.ru"  # e-mail для отправки чека
        kkm.Customer.Phone = "+79001234567"  # телефон покупателя
        kkm.Customer.DateOfBirth = "01.01.1990"  # дата рождения (отдельные сценарии ФФД)
        kkm.Customer.Citizenship = "643"  # гражданство (код ОКСМ)
        kkm.Customer.DocumentTypeCode = "21"  # код вида документа, удостоверяющего личность
        kkm.Customer.DocumentData = "4509 123456"  # реквизиты документа
        kkm.Customer.Address = "г. Москва, ул. Ленина, д. 1"  # адрес покупателя

        # Агент и поставщик в заголовке чека:
        kkm.AgentSign = AgentType.Agent  # признак агента
        kkm.Agent = Agent()
        kkm.Agent.PayingAgentOperation = "Приём платежей"  # наименование операции агента
        kkm.Agent.PayingAgentPhone = ["+79001234567"]  # телефон платёжного агента
        kkm.Agent.ReceivePaymentsOperatorPhone = ["+79001234567"]  # телефон оператора по приёму платежей
        kkm.Agent.MoneyTransferOperatorPhone = ["+79001234567"]  # телефон оператора перевода
        kkm.Agent.MoneyTransferOperatorName = "ООО Рога и копыта"  # наименование оператора перевода
        kkm.Agent.MoneyTransferOperatorAddress = "г. Москва, ул. Ленина, д. 1"  # адрес оператора перевода
        kkm.Agent.MoneyTransferOperatorVatin = "7701234560"  # ИНН оператора перевода
        kkm.Vendor = Vendor()
        kkm.Vendor.Name = "ООО Ромашка"  # наименование поставщика
        kkm.Vendor.Vatin = "7701234560"  # ИНН поставщика
        kkm.Vendor.Phones = ["+79001234567", "+79007654321"]  # телефоны поставщика

        kkm.UserAttribute = UserAttribute()
        kkm.UserAttribute.Name = "НомерЗаказа"  # имя пользовательского реквизита чека
        kkm.UserAttribute.Value = "42"  # значение (номер заказа в учётной системе)
        kkm.OperationalAttribute = OperationalAttribute()
        kkm.OperationalAttribute.DateTime = "03.09.2026"  # дата/время операции (операционный реквизит)
        kkm.OperationalAttribute.OperationId = 42  # идентификатор операции
        kkm.OperationalAttribute.OperationData = "Оплата по договору"  # данные операции
        kkm.IndustryAttribute = Industry()
        kkm.IndustryAttribute.IdentifierFoiv = "030"  # идентификатор ФОИВ (отраслевой реквизит)
        kkm.IndustryAttribute.DocumentDate = "21.11.2023"  # дата нормативного акта ФОИВ
        kkm.IndustryAttribute.DocumentNumber = "1944"  # номер нормативного акта
        kkm.IndustryAttribute.AttributeValue = (
            "UUID=8f3a9d1c-7e2b-4a5f-9c8d-1e2f3a4b5c6d&Time=1746530733410"  # значение отраслевого реквизита
        )

        # Детализация безналичной оплаты (AddElectronicPaymentInfo) — по строке на каждый вид:
        add_electronic_payment(kkm, 10, ElectronicPaymentMethod.FullPrepayment, "M=0", "Не определено")
        add_electronic_payment(kkm, 10, ElectronicPaymentMethod.PartialPrepayment, "M=1", "Банковская карта")
        add_electronic_payment(kkm, 10, ElectronicPaymentMethod.Advance, "M=2", "СБП")
        add_electronic_payment(kkm, 10, ElectronicPaymentMethod.FullPayment, "RRN=123456789012", "Карта *1234")
        add_electronic_payment(kkm, 10, ElectronicPaymentMethod.PartialPaymentAndCredit, "M=4", "Перевод с банка")
        add_electronic_payment(kkm, 10, ElectronicPaymentMethod.CreditTransfer, "M=5", "Эл. кошелёк")
        add_electronic_payment(kkm, 10, ElectronicPaymentMethod.CreditPayment, "M=6", "Иной безнал")

        # Нефискальные строки на чековой ленте:
        add_text(kkm, "[center]Комплексный чек: объекты, НДС, агент, маркировка", "Big", "center")
        add_separator(kkm, LineStyle.Dotted)  # линия-разделитель на ленте

        # Каталог SignCalculationObject — по одному предмету расчёта на строку.
        # Предмет расчёта — товар; на строке же заданы реквизиты агента и поставщика.
        line1 = add_position(
            kkm,
            "Товар",
            2,
            6,
            Decimal("10.0"),
            "none",  # без НДС
            SignCalculationObject.Goods,  # предмет расчёта — товар
            SignMethodCalculation.FullPrepayment,  # способ расчёта — предоплата 100%
            MeasureOfQuantity.Piece,
        )  # мера количества — штуки
        line1.DiscountSum = Decimal(2)  # скидка уменьшает сумму строки
        line1.TaxSum = Decimal(0)  # сумма НДС по строке
        line1.Department = 1  # отдел (секция) на ККТ
        line1.AdditionalAttribute = "Доп. реквизит товара"  # доп. реквизит предмета расчёта (тег 1191)
        line1.Agent = Agent()
        line1.Agent.PayingAgentOperation = "Приём платежей"  # наименование операции агента по строке
        line1.Agent.PayingAgentPhone = ["+79001234567"]  # телефон платёжного агента
        line1.Agent.ReceivePaymentsOperatorPhone = ["+79001234567"]  # телефон оператора по приёму платежей
        line1.Agent.MoneyTransferOperatorPhone = ["+79001234567"]  # телефон оператора перевода
        line1.Agent.MoneyTransferOperatorName = "ООО Рога и копыта"  # наименование оператора перевода
        line1.Agent.MoneyTransferOperatorAddress = "г. Москва, ул. Ленина, д. 1"  # адрес оператора перевода
        line1.Agent.MoneyTransferOperatorVatin = "7701234560"  # ИНН оператора перевода
        line1.Vendor = Vendor()
        line1.Vendor.Name = "ООО Ромашка"  # наименование поставщика
        line1.Vendor.Vatin = "7701234560"  # ИНН поставщика
        line1.Vendor.Phones = ["+79001234567", "+79007654321"]  # телефоны поставщика

        # Предмет расчёта — подакцизный товар; акциз, страна, ГТД и агент по строке.
        line2 = add_position(
            kkm,
            "Подакцизный товар",
            1,
            10,
            Decimal("10.0"),
            "20",  # ставка НДС 20%
            SignCalculationObject.ExcisableGoods,  # предмет расчёта — подакцизный товар
            SignMethodCalculation.PartialPrepayment,  # способ расчёта — предоплата
            MeasureOfQuantity.Piece,
        )  # мера количества — штуки
        line2.DiscountSum = Decimal(0)  # скидка уменьшает сумму строки; 0 — без скидки
        line2.TaxSum = Decimal("1.67")  # сумма НДС по строке
        line2.Department = 2  # отдел (секция) на ККТ
        line2.AdditionalAttribute = "Подакциз"  # доп. реквизит предмета расчёта (тег 1191)
        line2.ExciseAmount = Decimal("5.5")  # сумма акциза
        line2.CountryOfOrigin = "643"  # код страны происхождения (ОКСМ), 643 = РФ
        line2.CustomsDeclaration = "10009100/220211/0001122"  # номер таможенной декларации
        line2.AgentSign = AgentType.Agent  # признак агента по строке
        line2.Agent = Agent()
        line2.Agent.PayingAgentOperation = "Приём платежей"  # наименование операции агента
        line2.Agent.PayingAgentPhone = ["+79001234567"]  # телефон платёжного агента
        line2.Agent.ReceivePaymentsOperatorPhone = ["+79001234567"]  # телефон оператора по приёму платежей
        line2.Agent.MoneyTransferOperatorPhone = ["+79001234567"]  # телефон оператора перевода
        line2.Agent.MoneyTransferOperatorName = "ООО Рога и копыта"  # наименование оператора перевода
        line2.Agent.MoneyTransferOperatorAddress = "г. Москва, ул. Ленина, д. 1"  # адрес оператора перевода
        line2.Agent.MoneyTransferOperatorVatin = "7701234560"  # ИНН оператора перевода
        # Предмет расчёта — работа
        line3 = add_position(
            kkm,
            "Работа",
            1,
            10,
            Decimal("10.0"),
            "5",
            SignCalculationObject.Work,
            SignMethodCalculation.Advance,
            MeasureOfQuantity.Piece,
        )  # НДС 5% · работа · аванс · шт.
        line3.TaxSum = Decimal(0)  # сумма НДС по строке
        line3.AgentSign = AgentType.Agent  # признак агента по строке
        line3.Vendor = Vendor()
        line3.Vendor.Name = "ООО Ромашка"  # наименование поставщика
        line3.Vendor.Vatin = "7701234560"  # ИНН поставщика
        line3.Vendor.Phones = ["+79001234567", "+79007654321"]  # телефоны поставщика
        # Предмет расчёта — услуга; полный набор реквизитов агента на строке
        line4 = add_position(
            kkm,
            "Услуга",
            1,
            10,
            Decimal("10.0"),
            "5/105",
            SignCalculationObject.Service,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 5/105 · услуга · полный расчёт · шт.
        line4.TaxSum = Decimal(0)  # сумма НДС по строке
        line4.AgentSign = AgentType.Agent  # признак агента по строке
        line4.Agent = Agent()
        line4.Agent.PayingAgentOperation = "Приём платежей"  # наименование операции агента
        line4.Agent.PayingAgentPhone = ["+79001234567"]  # телефон платёжного агента
        line4.Agent.ReceivePaymentsOperatorPhone = ["+79001234567"]  # телефон оператора по приёму платежей
        line4.Agent.MoneyTransferOperatorPhone = ["+79001234567"]  # телефон оператора перевода
        line4.Agent.MoneyTransferOperatorName = "ООО Рога и копыта"  # наименование оператора перевода
        line4.Agent.MoneyTransferOperatorAddress = "г. Москва, ул. Ленина, д. 1"  # адрес оператора перевода
        line4.Agent.MoneyTransferOperatorVatin = "7701234560"  # ИНН оператора перевода
        line4.Vendor = Vendor()
        line4.Vendor.Name = "ООО Ромашка"  # наименование поставщика
        line4.Vendor.Vatin = "7701234560"  # ИНН поставщика
        line4.Vendor.Phones = ["+79001234567", "+79007654321"]  # телефоны поставщика
        # Предмет расчёта — ставка азартной игры
        line5 = add_position(
            kkm,
            "Ставка азартной игры",
            1,
            10,
            Decimal("10.0"),
            "7",
            SignCalculationObject.GamblingStake,
            SignMethodCalculation.PartialPaymentAndCredit,
            MeasureOfQuantity.Piece,
        )  # НДС 7% · ставка азартной игры · частичный расчёт и кредит · шт.
        line5.TaxSum = Decimal(0)  # сумма НДС по строке
        line5.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — выигрыш азартной игры
        line6 = add_position(
            kkm,
            "Выигрыш азартной игры",
            1,
            10,
            Decimal("10.0"),
            "7/107",
            SignCalculationObject.GamblingPrize,
            SignMethodCalculation.CreditTransfer,
            MeasureOfQuantity.Piece,
        )  # НДС 7/107 · выигрыш азартной игры · передача в кредит · шт.
        line6.TaxSum = Decimal(0)  # сумма НДС по строке
        line6.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — лотерейный билет
        line7 = add_position(
            kkm,
            "Лотерейный билет",
            1,
            10,
            Decimal("10.0"),
            "10",
            SignCalculationObject.LotteryTicket,
            SignMethodCalculation.CreditPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 10% · лотерейный билет · оплата кредита · шт.
        line7.TaxSum = Decimal(0)  # сумма НДС по строке
        line7.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — выигрыш лотереи
        line8 = add_position(
            kkm,
            "Выигрыш лотереи",
            1,
            10,
            Decimal("10.0"),
            "10/110",
            SignCalculationObject.LotteryPrize,
            SignMethodCalculation.FullPrepayment,
            MeasureOfQuantity.Piece,
        )  # НДС 10/110 · выигрыш лотереи · предоплата 100% · шт.
        line8.TaxSum = Decimal(0)  # сумма НДС по строке
        line8.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — предоставление РИД
        line9 = add_position(
            kkm,
            "Предоставление РИД",
            1,
            10,
            Decimal("10.0"),
            "20",
            SignCalculationObject.IntellectualProperty,
            SignMethodCalculation.PartialPrepayment,
            MeasureOfQuantity.Piece,
        )  # НДС 20% · РИД · предоплата · шт.
        line9.TaxSum = Decimal(0)  # сумма НДС по строке
        line9.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — платёж
        line10 = add_position(
            kkm,
            "Платёж",
            1,
            10,
            Decimal("10.0"),
            "20/120",
            SignCalculationObject.Advance,
            SignMethodCalculation.Advance,
            MeasureOfQuantity.Piece,
        )  # НДС 20/120 · платёж · аванс · шт.
        line10.TaxSum = Decimal(0)  # сумма НДС по строке
        line10.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — агентское вознаграждение
        line11 = add_position(
            kkm,
            "Агентское вознаграждение",
            1,
            10,
            Decimal("10.0"),
            "20",
            SignCalculationObject.AgentFee,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 20% · агентское вознаграждение · полный расчёт · шт.
        line11.TaxSum = Decimal(0)  # сумма НДС по строке
        line11.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — составной предмет расчёта (выплата)
        line12 = add_position(
            kkm,
            "Составной предмет расчёта",
            1,
            10,
            Decimal("10.0"),
            "20/120",
            SignCalculationObject.Payout,
            SignMethodCalculation.PartialPaymentAndCredit,
            MeasureOfQuantity.Piece,
        )  # НДС 20/120 · выплата · частичный расчёт и кредит · шт.
        line12.TaxSum = Decimal(0)  # сумма НДС по строке
        line12.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — иной предмет расчёта
        line13 = add_position(
            kkm,
            "Иной предмет расчёта",
            1,
            10,
            Decimal("10.0"),
            "22",
            SignCalculationObject.Other,
            SignMethodCalculation.CreditTransfer,
            MeasureOfQuantity.Other,
        )  # НДС 22% · иное · передача в кредит · мера «иное»
        line13.TaxSum = Decimal(0)  # сумма НДС по строке
        line13.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — имущественное право
        line14 = add_position(
            kkm,
            "Имущественное право",
            1,
            10,
            Decimal("10.0"),
            "22/122",
            SignCalculationObject.PropertyRight,
            SignMethodCalculation.CreditPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 22/122 · имущественное право · оплата кредита · шт.
        line14.TaxSum = Decimal(0)  # сумма НДС по строке
        line14.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — внереализационный доход
        line15 = add_position(
            kkm,
            "Внереализационный доход",
            1,
            10,
            Decimal("10.0"),
            "none",
            SignCalculationObject.NonOperatingIncome,
            SignMethodCalculation.FullPrepayment,
            MeasureOfQuantity.Piece,
        )  # без НДС · внереализационный доход · предоплата 100% · шт.
        line15.TaxSum = Decimal(0)  # сумма НДС по строке
        line15.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — иные платежи (страховые взносы)
        line16 = add_position(
            kkm,
            "Страховые взносы",
            1,
            10,
            Decimal("10.0"),
            "0",
            SignCalculationObject.OtherPayments,
            SignMethodCalculation.PartialPrepayment,
            MeasureOfQuantity.Piece,
        )  # НДС 0% · иные платежи · предоплата · шт.
        line16.TaxSum = Decimal(0)  # сумма НДС по строке
        line16.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — торговый сбор
        line17 = add_position(
            kkm,
            "Торговый сбор",
            1,
            10,
            Decimal("10.0"),
            "5",
            SignCalculationObject.TradeFee,
            SignMethodCalculation.Advance,
            MeasureOfQuantity.Piece,
        )  # НДС 5% · торговый сбор · аванс · шт.
        line17.TaxSum = Decimal(0)  # сумма НДС по строке
        line17.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — курортный сбор
        line18 = add_position(
            kkm,
            "Курортный сбор",
            1,
            10,
            Decimal("10.0"),
            "5/105",
            SignCalculationObject.TouristTax,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 5/105 · курортный сбор · полный расчёт · шт.
        line18.TaxSum = Decimal(0)  # сумма НДС по строке
        line18.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — залог
        line19 = add_position(
            kkm,
            "Залог",
            1,
            10,
            Decimal("10.0"),
            "7",
            SignCalculationObject.Deposit,
            SignMethodCalculation.PartialPaymentAndCredit,
            MeasureOfQuantity.Piece,
        )  # НДС 7% · залог · частичный расчёт и кредит · шт.
        line19.TaxSum = Decimal(0)  # сумма НДС по строке
        line19.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — расход
        line20 = add_position(
            kkm,
            "Расход",
            1,
            10,
            Decimal("10.0"),
            "7/107",
            SignCalculationObject.Expense,
            SignMethodCalculation.CreditTransfer,
            MeasureOfQuantity.Piece,
        )  # НДС 7/107 · расход · передача в кредит · шт.
        line20.TaxSum = Decimal(0)  # сумма НДС по строке
        line20.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — взносы на ОПС ИП
        line21 = add_position(
            kkm,
            "Взносы на ОПС ИП",
            1,
            10,
            Decimal("10.0"),
            "10",
            SignCalculationObject.PensionContributionIp,
            SignMethodCalculation.CreditPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 10% · взносы на ОПС ИП · оплата кредита · шт.
        line21.TaxSum = Decimal(0)  # сумма НДС по строке
        line21.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — взносы на ОПС
        line22 = add_position(
            kkm,
            "Взносы на ОПС",
            1,
            10,
            Decimal("10.0"),
            "10/110",
            SignCalculationObject.PensionContribution,
            SignMethodCalculation.FullPrepayment,
            MeasureOfQuantity.Piece,
        )  # НДС 10/110 · взносы на ОПС · предоплата 100% · шт.
        line22.TaxSum = Decimal(0)  # сумма НДС по строке
        line22.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — взносы на ОМС ИП
        line23 = add_position(
            kkm,
            "Взносы на ОМС ИП",
            1,
            10,
            Decimal("10.0"),
            "20",
            SignCalculationObject.MedicalContributionIp,
            SignMethodCalculation.PartialPrepayment,
            MeasureOfQuantity.Piece,
        )  # НДС 20% · взносы на ОМС ИП · предоплата · шт.
        line23.TaxSum = Decimal(0)  # сумма НДС по строке
        line23.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — взносы на ОМС
        line24 = add_position(
            kkm,
            "Взносы на ОМС",
            1,
            10,
            Decimal("10.0"),
            "20/120",
            SignCalculationObject.MedicalContribution,
            SignMethodCalculation.Advance,
            MeasureOfQuantity.Piece,
        )  # НДС 20/120 · взносы на ОМС · аванс · шт.
        line24.TaxSum = Decimal(0)  # сумма НДС по строке
        line24.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — взносы на ОСС
        line25 = add_position(
            kkm,
            "Взносы на ОСС",
            1,
            10,
            Decimal("10.0"),
            "20",
            SignCalculationObject.SocialContribution,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 20% · взносы на ОСС · полный расчёт · шт.
        line25.TaxSum = Decimal(0)  # сумма НДС по строке
        line25.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — платёж казино
        line26 = add_position(
            kkm,
            "Платёж казино",
            1,
            10,
            Decimal("10.0"),
            "20/120",
            SignCalculationObject.CasinoPayment,
            SignMethodCalculation.PartialPaymentAndCredit,
            MeasureOfQuantity.Piece,
        )  # НДС 20/120 · платёж казино · частичный расчёт и кредит · шт.
        line26.TaxSum = Decimal(0)  # сумма НДС по строке
        line26.AgentSign = AgentType.Agent  # признак агента по строке
        # Предмет расчёта — выдача денежных средств банковским платёжным агентом
        line27 = add_position(
            kkm,
            "Выдача денежных средств",
            1,
            10,
            Decimal("10.0"),
            "22",
            SignCalculationObject.CashWithdrawalByAgent,
            SignMethodCalculation.CreditTransfer,
            MeasureOfQuantity.Piece,
        )  # НДС 22% · выдача ДС агентом · передача в кредит · шт.
        line27.TaxSum = Decimal(0)  # сумма НДС по строке
        line27.AgentSign = AgentType.Agent  # признак агента по строке

        # Предмет расчёта — подакцизный маркированный товар без КИ (АТНМ)
        line28 = add_position(
            kkm,
            "АТНМ",
            1,
            10,
            Decimal("10.0"),
            "20",
            SignCalculationObject.АТНМ,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 20% · АТНМ · полный расчёт · шт.
        line28.TaxSum = Decimal("1.67")  # сумма НДС по строке
        line28.AgentSign = AgentType.Agent  # признак агента по строке
        line28.ExciseAmount = Decimal("12.3")  # сумма акциза
        line28.CountryOfOrigin = "276"  # код страны происхождения (ОКСМ), 276 = Германия
        line28.CustomsDeclaration = "10009100/140923/0001122"  # номер таможенной декларации

        # Предмет расчёта — подакцизный маркированный товар с КИ (АТМ)
        line29 = add_position(
            kkm,
            "АТМ",
            1,
            10,
            Decimal("10.0"),
            "20",
            SignCalculationObject.АТМ,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 20% · АТМ · полный расчёт · шт.
        line29.TaxSum = Decimal("1.67")  # сумма НДС по строке
        line29.AgentSign = AgentType.Agent  # признак агента по строке
        line29.ExciseAmount = Decimal("185.4")  # сумма акциза
        line29.CountryOfOrigin = "276"  # код страны происхождения (ОКСМ), 276 = Германия
        line29.CustomsDeclaration = "10009100/140923/0001122"  # номер таможенной декларации
        line29.AdditionalAttribute = "Импорт АТМ"  # доп. реквизит предмета расчёта (тег 1191)
        # Код марки в формате Base64
        line29.Marking = Marking()
        line29.Marking.Code = "MDQ2MDE2NTMwMzU4MjlIO2RWKWJGQUJWVWRHVno="
        # GTIN
        line29.Marking.Gtin = "04601653035829"
        line29.Industry = Industry()
        line29.Industry.IdentifierFoiv = "030"
        line29.Industry.DocumentDate = "21.11.2023"
        line29.Industry.DocumentNumber = "1944"
        line29.Industry.AttributeValue = "UUID=8f3a9d1c-7e2b-4a5f-9c8d-1e2f3a4b5c6d&Time=1746530733410"

        # Предмет расчёта — маркированный товар без КИ (ТНМ)
        line30 = add_position(
            kkm,
            "ТНМ",
            1,
            10,
            Decimal("10.0"),
            "10",
            SignCalculationObject.ТНМ,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 10% · ТНМ · полный расчёт · шт.
        line30.TaxSum = Decimal(0)  # сумма НДС по строке
        line30.AgentSign = AgentType.Agent  # признак агента по строке

        # Предмет расчёта — маркированный товар с КИ (ТМ)
        line31 = add_position(
            kkm,
            "ТМ",
            1,
            10,
            Decimal("10.0"),
            "10",
            SignCalculationObject.ТМ,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )  # НДС 10% · ТМ · полный расчёт · шт.
        line31.TaxSum = Decimal("0.91")  # сумма НДС по строке
        line31.AgentSign = AgentType.Agent  # признак агента по строке
        # Код марки в формате Base64
        line31.Marking = Marking()
        line31.Marking.Code = "MDEwNDY4MDc0ODU5MDE4NDIxNW1xdV9lHTkzZEdWeg=="
        # Дробное количество штучного ТМ (тег 1291): Quantity=1, дробь 1/4 из упаковки
        line31.Fractional = FractionalQuantity()
        line31.Fractional.Numerator = 1
        line31.Fractional.Denominator = 4
        line31.Industry = Industry()
        line31.Industry.IdentifierFoiv = "030"
        line31.Industry.DocumentDate = "21.11.2023"
        line31.Industry.DocumentNumber = "1944"
        line31.Industry.AttributeValue = "UUID=8f3a9d1c-7e2b-4a5f-9c8d-1e2f3a4b5c6d&Time=1746530733410"

        # Предмет расчёта — маркированный товар с КИ, продажа по весу; цена = МРЦ 1800 ₽ из кода (тег 8005)
        line32 = add_position(
            kkm,
            "Сыр",
            Decimal("0.5"),
            1800,
            Decimal("900.0"),
            "10",
            SignCalculationObject.ТМ,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Kilogram,
        )  # НДС 10% · ТМ · полный расчёт · кг
        line32.TaxSum = Decimal("81.82")  # сумма НДС по строке
        line32.AgentSign = AgentType.Agent  # признак агента по строке
        # Код марки в формате Base64
        line32.Marking = Marking()
        line32.Marking.Code = "MDEwNDYxMDEzNjI4MDU3MTIxJTAwOGlWax04MDA1MTgwMDAwHTkzZEdWeg=="
        line32.Industry = Industry()
        line32.Industry.IdentifierFoiv = "030"
        line32.Industry.DocumentDate = "21.11.2023"
        line32.Industry.DocumentNumber = "1944"
        line32.Industry.AttributeValue = "UUID=8f3a9d1c-7e2b-4a5f-9c8d-1e2f3a4b5c6d&Time=1746530733410"

        # Нефискальные строки после позиций:
        add_barcode(kkm, "QR", "https://shop.ru", "center")  # QR на ленте
        # Картинка на ленте (Base64 PNG):
        add_picture(kkm, example_picture("receipt-logo.png"), PictureAlignment.Right)
        add_separator(kkm, LineStyle.Dotted)  # линия-разделитель

        # Несколько видов оплаты (суммы должны сходиться с итогом чека):
        kkm.Payments.Cash = Decimal(940)  # оплата наличными
        kkm.Payments.ElectronicPayment = Decimal(70)  # оплата безналичными (карта, СБП и т.д.)
        kkm.Payments.AdvancePayment = Decimal(70)  # зачёт выданного аванса
        kkm.Payments.Credit = Decimal(70)  # постоплата (в кредит)
        kkm.Payments.CashProvision = Decimal(60)  # встречное предоставление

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
