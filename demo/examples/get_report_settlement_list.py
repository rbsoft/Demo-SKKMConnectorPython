from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import report_rows


class GetReportSettlementList(Sample):
    GroupPath = "Работа с ККМ|Отчеты"
    Title = "Список отчётов расчётов"
    SortOrder = 3
    ConnectorMethod = "GetReportSettlementList"

    def GetReportSettlementListByPeriod(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName

        # Период необязателен (пусто в панели — from/to не уходят):
        kkm.ReportFrom = self.fromDate
        kkm.ReportTo = self.toDate
        # Смена и признак обработки необязательны:
        kkm.ShiftNumber = self.shiftNumber
        kkm.ProcessedFilter = self.isProcessed

        kkm.GetReportSettlementList()
        if kkm.Ok:
            for report in report_rows(kkm, "GetReportSettlementList"):
                self._write(f"{report.Key}: {report.Value} — {report.Description}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
