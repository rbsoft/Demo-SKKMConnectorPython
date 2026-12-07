from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class GetFiscalSign(Sample):
    GroupPath = "Работа с ККМ|Печать чеков"
    Title = "Фискальный признак"
    SortOrder = 6
    ConnectorMethod = "GetFiscalSign"

    def GetFiscalSignByDocNumber(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        # Номер фискального документа (ФД):
        kkm.CheckNumber = self.checkNumber
        kkm.GetFiscalSign()
        if kkm.Ok:
            self._write(f"Фискальный признак чека: {response_field(kkm, 'FiscalSign')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
