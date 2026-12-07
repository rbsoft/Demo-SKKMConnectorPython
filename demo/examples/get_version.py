from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class GetVersion(Sample):
    GroupPath = "Служебные"
    Title = "Текущая версия сервера"
    SortOrder = 1
    ConnectorMethod = "GetVersion"

    def GetGetVersion(self) -> DemoConnector:
        kkm = self.kkm
        kkm.GetVersion()
        if kkm.Ok:
            self._write(f"Версия Сервера ККМ: {response_field(kkm, 'ServerVersion')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
