from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class GetDeviceListByPool(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Список ККТ по пулу"
    SortOrder = 1
    ConnectorMethod = "GetDeviceListByPool"

    def GetGetDeviceListByPool(self) -> DemoConnector:
        kkm = self.kkm
        # Имя пула ККТ на сервере СККМ:
        kkm.PoolName = self.pool
        kkm.GetDeviceListByPool()
        if kkm.Ok:
            for kkt in kkm.Devices:
                self._write(f"Имя ККТ: {kkt.DeviceName} Драйвер: {kkt.Driver} Статус: {kkt.DeviceStatusDescription}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
