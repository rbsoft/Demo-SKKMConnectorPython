from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample


class OpenSessionRegistrationKM(Sample):
    GroupPath = "Работа с ККМ|Работа с маркировкой"
    Title = "Открыть сессию КМ"
    SortOrder = 1
    ConnectorMethod = "OpenSessionRegistrationKM"

    def PostOpenSessionRegistrationKM(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.OpenSessionRegistrationKM()
        if kkm.Ok:
            self._write("Сессия регистрации КМ открыта")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
