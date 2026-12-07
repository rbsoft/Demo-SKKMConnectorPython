from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from rbsoftskkm import Cashier


class PrintCheckCopy(Sample):
    GroupPath = "Работа с ККМ|Печать чеков"
    Title = "Копия чека по id"
    NeedDocumentId = True
    SortOrder = 2
    ConnectorMethod = "PrintCheckCopy"

    def PostPrintCheckCopy(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        # DocId ранее пробитого чека (PrintCheck*, GetCheckList или панель) — по нему печатают копию на ленте:
        kkm.DocumentId = self.documentId
        kkm.PrintCheckCopy()
        if kkm.Ok:
            self._write("Копия распечатана!")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
