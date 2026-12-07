from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class Cash(Sample):
    GroupPath = "Работа с ККМ|Денежный ящик"
    Title = "Остаток в ящике"
    SortOrder = 1
    ConnectorMethod = "GetCash"

    def GetCash(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.GetCash()
        if kkm.Ok:
            self._write(f"Остаток наличных в денежном ящике: {response_field(kkm, 'CashBalance')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
