from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class CloseSessionRegistrationKM(Sample):
    GroupPath = "Работа с ККМ|Работа с маркировкой"
    Title = "Закрыть сессию КМ"
    SortOrder = 2
    ConnectorMethod = "CloseSessionRegistrationKM"

    def PostCloseSessionRegistrationKM(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.CloseSessionRegistrationKM()
        if kkm.Ok:
            self._write("Сессия регистрации КМ открыта")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
