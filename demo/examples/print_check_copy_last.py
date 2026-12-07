from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class PrintCheckCopyLast(Sample):
    GroupPath = "Работа с ККМ|Печать чеков"
    Title = "Копия последнего чека"
    SortOrder = 3
    ConnectorMethod = "PrintCheckCopyLast"

    def PostPrintCheckCopyLast(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.PrintCheckCopyLast()
        if kkm.Ok:
            self._write("Копия последнего чека распечатана!")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
