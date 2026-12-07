from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import counter_rows, response_field


class Totals(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Итоги смены"
    SortOrder = 9
    ConnectorMethod = "GetTotals"

    def GetTotals(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.GetTotals()
        if kkm.Ok:
            self._write(f"Имя устройства: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Сумма наличных в денежном ящике: {response_field(kkm, 'CashBalance')}")
            self._write(f"Сумма внесений: {response_field(kkm, 'ShiftIncomeSum')}")
            self._write(f"Кол-во внесений: {response_field(kkm, 'ShiftIncomeCount')}")
            self._write(f"Сумма выемок: {response_field(kkm, 'ShiftOutcomeSum')}")
            self._write(f"Кол-во выемок: {response_field(kkm, 'ShiftOutcomeCount')}")
            for counter in counter_rows(kkm):
                self._write(
                    f"Операция: {counter.Operation} кол-во: {counter.Count} сумма: {counter.Sum} корр. кол-во: {counter.SalesCorrectionCount} корр. сумма: {counter.SalesCorrectionSum} наличные: {counter.Cash} безнал: {counter.Electronically} аванс: {counter.Prepaid} кредит: {counter.Credit} бартер: {counter.Barter} скидка сумма: {counter.DiscountSum} скидка кол-во: {counter.DiscountCount} надбавка сумма: {counter.AddingSum} надбавка кол-во: {counter.AddingCount}"
                )
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
