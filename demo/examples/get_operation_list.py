from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class GetOperationList(Sample):
    GroupPath = "Работа с ККМ|Операции"
    Title = "Список операций"
    SortOrder = 6

    def GetGetOperationList(self) -> DemoConnector:
        kkm = self.kkm
        kkm.ReportFrom = self.fromDate
        kkm.ReportTo = self.toDate
        kkm.GetOperationList()

        return kkm
