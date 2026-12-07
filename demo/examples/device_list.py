from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class DeviceList(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Список ККМ"
    SortOrder = 0
    ConnectorMethod = "GetDeviceList"

    def GetDeviceList(self) -> DemoConnector:
        kkm = self.kkm
        kkm.GetDeviceList()
        if kkm.Ok:
            for kkt in kkm.Devices:
                self._write(f"Имя ККТ: {kkt.DeviceName} Драйвер: {kkt.Driver} Статус: {kkt.DeviceStatusDescription}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
