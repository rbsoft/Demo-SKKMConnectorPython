from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class ShiftList(Sample):
    GroupPath = "Работа с ККМ|Кассовые смены"
    Title = "Список закрытий смен"
    SortOrder = 7

    def GetShiftList(self) -> DemoConnector:
        kkm = self.kkm
        kkm.DeviceName = self.deviceName
        kkm.ReportFrom = self.fromDate
        kkm.ReportTo = self.toDate
        kkm.GetShiftList()

        if not kkm.Ok:
            raise RuntimeError(kkm.ErrorDescription)

        return kkm
