from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field
from rbsoftskkm import Cashier


class CashOutAsync(Sample):
    GroupPath = "Работа с ККМ|Денежный ящик"
    Title = "Асинхронная выемка наличных"
    SortOrder = 7
    ConnectorMethod = "CashOutAsync"

    def PostCashOutAsync(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # Сумма выемки наличных из денежного ящика (руб.):
        kkm.CashAmount = self.cashAmount
        kkm.CashOutAsync()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
