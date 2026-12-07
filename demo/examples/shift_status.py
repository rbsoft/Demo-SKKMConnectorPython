from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class ShiftStatus(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Статус смены"
    SortOrder = 8
    ConnectorMethod = "GetShiftStatus"

    def GetShiftStatus(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.GetShiftStatus()
        if kkm.Ok:
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Состояние смены: {response_field(kkm, 'ShiftState')}")
            self._write(f"Количество непереданных документов: {response_field(kkm, 'BacklogDocumentsCounter')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
