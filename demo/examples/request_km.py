from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class RequestKM(Sample):
    GroupPath = "Работа с ККМ|Работа с маркировкой"
    Title = "Проверка КМ"
    NeedGuid = True
    GuidOptional = True
    SortOrder = 3
    ConnectorMethod = "RequestKM"

    def PostRequestKM(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName

        # Уникальный код запроса (Guid) коннектор генерирует сам
        # он понадобится для ConfirmKM. Заданный в поле Guid не используется.
        kkm.NotSendToServer = self.notSendToServer
        # Ждать ответ ОИСМ в этом же вызове:
        kkm.WaitForResult = self.waitForResult
        # КМ в Base64 (как в DataMatrix) для RequestKM:
        kkm.MarkingCode = self.markingCode
        # Планируемый статус товара (таблица 105 ФФД) при продаже/возврате:
        kkm.PlannedStatus = self.plannedStatus
        # Количество маркированного товара:
        kkm.MarkingQuantity = self.markingQuantity
        # Единица измерения количества:
        kkm.MeasureOfQuantity = self.measureOfQuantity
        # Числитель дробного количества (весовой товар):
        kkm.FractionalQuantityNumerator = self.fractionalQuantityNumerator
        # Знаменатель дробного количества:
        kkm.FractionalQuantityDenominator = self.fractionalQuantityDenominator
        kkm.RequestKM()
        if kkm.Ok:
            self._write(f"Связь с ОИСМ: {response_field(kkm, 'IsmConnected')}")
            self._write(f"Проверка формата кода: {response_field(kkm, 'FormatChecking')}")
            self._write(f"Проверка кода маркировки: {response_field(kkm, 'Checking')}")
            self._write(f"Результат проверки: {response_field(kkm, 'CheckingResult')}")
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
