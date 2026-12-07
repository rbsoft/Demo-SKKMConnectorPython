from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import report_rows


class VerifyMarkingTsPiot(Sample):
    GroupPath = "Работа с ККМ|Работа с маркировкой"
    Title = "Проверка КМ ТС ПИоТ"
    SortOrder = 7
    ConnectorMethod = "VerifyMarkingTsPiot"

    def PostVerifyMarkingTsPiot(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName

        # Список КМ (Cis/DataMatrix), несколько КМ перечисляем через запятую:
        kkm.MarkingCodes = [code.strip() for code in self.codes.split(",") if code.strip()]
        kkm.VerifyMarkingTsPiot()
        if kkm.Ok:
            for report in report_rows(kkm, "VerifyMarkingTsPiot"):
                self._write(
                    f"{report.Key}: {report.Value}" + (f" — {report.Description}" if report.Description else "")
                )
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
