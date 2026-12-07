from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import counter_rows, response_field


class OverAll(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Общие счётчики"
    SortOrder = 13
    ConnectorMethod = "GetOverall"

    def GetOverall(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.GetOverall()
        if kkm.Ok:
            self._write(f"Не обнуляемая сумма: {response_field(kkm, 'NonZeroSum')}")
            self._write(f"Сумма наличных в денежном ящике: {response_field(kkm, 'CashAmount')}")
            for counter in counter_rows(kkm):
                self._write(
                    f"Операция: {counter.Operation} кол-во: {counter.Count} сумма: {counter.Sum} корр. кол-во: {counter.SalesCorrectionCount} корр. сумма: {counter.SalesCorrectionSum} наличные: {counter.Cash} безнал: {counter.Electronically} аванс: {counter.Prepaid} кредит: {counter.Credit} бартер: {counter.Barter} скидка сумма: {counter.DiscountSum} скидка кол-во: {counter.DiscountCount} надбавка сумма: {counter.AddingSum} надбавка кол-во: {counter.AddingCount}"
                )
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
