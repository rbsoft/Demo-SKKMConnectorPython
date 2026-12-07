from __future__ import annotations

from decimal import Decimal

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.receipt import add_position
from demo.response_text import response_field
from rbsoftskkm import Cashier, CheckType, MeasureOfQuantity, SignCalculationObject, SignMethodCalculation, TaxSystem


class CheckSampleAllVat(Sample):
    GroupPath = "Работа с ККМ|Печать чеков|Примеры чеков"
    Title = "Все ставки НДС"
    SortOrder = 10
    ConnectorMethod = "PrintCheck"

    def PostCheckSampleAllVat(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        kkm.NewRequest()
        kkm.PaymentType = CheckType.Sale
        kkm.TaxVariant = TaxSystem.ОСН

        add_position(
            kkm,
            "Товар без НДС",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "none",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 0%",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "0",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 5%",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "5",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 5/105",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "5/105",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 7%",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "7",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 7/107",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "7/107",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 10%",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "10",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 10/110",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "10/110",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 18%",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "18",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 18/118",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "18/118",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 20%",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "20",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 20/120",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "20/120",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 22%",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "22",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )
        add_position(
            kkm,
            "Товар НДС 22/122",
            Decimal("1"),
            Decimal("10"),
            Decimal("10"),
            "22/122",
            SignCalculationObject.Goods,
            SignMethodCalculation.FullPayment,
            MeasureOfQuantity.Piece,
        )

        kkm.Payments.Cash = Decimal("140")  # 14 × 10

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
