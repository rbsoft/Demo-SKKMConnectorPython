from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field
from rbsoftskkm import Cashier


class CashInAsync(Sample):
    GroupPath = "Работа с ККМ|Денежный ящик"
    Title = "Асинхронное внесение наличных"
    SortOrder = 3
    ConnectorMethod = "CashInAsync"

    def PostCashInAsync(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # Сумма внесения наличных в денежный ящик (руб.):
        kkm.CashAmount = self.cashAmount
        kkm.CashInAsync()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
