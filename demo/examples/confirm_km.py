from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class ConfirmKM(Sample):
    GroupPath = "Работа с ККМ|Работа с маркировкой"
    Title = "Подтвердить КМ"
    SortOrder = 5
    ConnectorMethod = "ConfirmKM"

    def PostConfirmKM(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        # Guid запроса
        kkm.RequestKmGuid = self.guid
        # Тип подтверждения
        kkm.ConfirmationType = self.confirmationType
        kkm.ConfirmKM()
        if kkm.Ok:
            self._write("КМ подтвержден")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
