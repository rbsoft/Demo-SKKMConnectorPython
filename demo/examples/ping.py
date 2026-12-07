from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class Ping(Sample):
    GroupPath = "Служебные"
    Title = "Проверка доступности сервера"
    SortOrder = 0
    ConnectorMethod = "Ping"

    def GetPing(self) -> DemoConnector:
        kkm = self.kkm
        kkm.Ping()
        if kkm.Ok:
            self._write(f"Название продукта: {response_field(kkm, 'Product')}")
            self._write(f"Версия Сервера ККМ: {response_field(kkm, 'ServerVersion')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
