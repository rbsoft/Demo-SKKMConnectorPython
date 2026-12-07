from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import report_rows, response_field


class GetQueueTask(Sample):
    GroupPath = "Работа с ККМ|Очередь"
    Title = "Актуальный статус задачи"
    NeedDocumentId = True
    ConnectorMethod = "GetQueueTask"

    def GetGetQueueTask(self) -> DemoConnector:
        kkm = self.kkm
        # Идентификатор документа
        kkm.DocumentId = self.documentId

        kkm.GetQueueTask()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            for report in report_rows(kkm, "GetQueueTask"):
                self._write(f"{report.Key}: {report.Value} — {report.Description}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
