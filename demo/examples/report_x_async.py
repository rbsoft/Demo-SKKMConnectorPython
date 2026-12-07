from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field
from rbsoftskkm import Cashier


class ReportXAsync(Sample):
    GroupPath = "Работа с ККМ|Кассовые смены"
    Title = "Асинхронное получение X-отчёта"
    SortOrder = 9
    ConnectorMethod = "ReportXAsync"

    def PostReportXAsync(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        kkm.ReportXAsync()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
