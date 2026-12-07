from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class ProcessingKMResult(Sample):
    GroupPath = "Работа с ККМ|Работа с маркировкой"
    Title = "Результат ОИСМ"
    SortOrder = 4
    ConnectorMethod = "GetProcessingKMResult"

    def GetGetProcessingKMResult(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.GetProcessingKMResult()
        if kkm.Ok:
            self._write(f"Уникальный идентификатор запроса: {response_field(kkm, 'Guid')}")
            self._write(f"Итог проверки кода маркировки в ОИСМ: {response_field(kkm, 'KmResult')}")
            self._write(f"Код результата: {response_field(kkm, 'ResultCode')}")
            self._write(f"Статус информации о коде маркировки (тег 2109): {response_field(kkm, 'StatusInfo')}")
            self._write(f"Код обработки запроса (тег 2105): {response_field(kkm, 'HandleCode')}")
            self._write(f"Статус получения результата от ОИСМ: {response_field(kkm, 'RequestStatus')}")
            if response_field(kkm, "CodeMarkInfo"):
                self._write(f"КИ/КиЗ: {response_field(kkm, 'CodeMarkInfo.Cis')}")
                self._write(f"Структура КИ/КиЗ валидна: {response_field(kkm, 'CodeMarkInfo.Valid')}")
                self._write(f"Криптопроверка пройдена: {response_field(kkm, 'CodeMarkInfo.Verified')}")
                self._write(f"КМ найден: {response_field(kkm, 'CodeMarkInfo.Found')}")
                self._write(f"GTIN: {response_field(kkm, 'CodeMarkInfo.Gtin')}")
                self._write(f"Товар продан: {response_field(kkm, 'CodeMarkInfo.Sold')}")
                self._write(f"КМ заблокирован: {response_field(kkm, 'CodeMarkInfo.IsBlocked')}")
                self._write(f"Текст ошибки: {response_field(kkm, 'CodeMarkInfo.Message')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
