from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class LineLength(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Ширина строки"
    SortOrder = 6
    ConnectorMethod = "GetLineLength"

    def GetLineLength(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.GetLineLength()
        if kkm.Ok:
            self._write(f"Ширина строки в символах: {response_field(kkm, 'DeviceLineLength')}")
            self._write(f"Ширина строки в пикселях: {response_field(kkm, 'DeviceLineLengthPixels')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
