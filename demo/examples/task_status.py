from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class TaskStatus(Sample):
    GroupPath = "Служебные"
    Title = "Статус задания"
    SortOrder = 2
    NeedDocumentId = True
    ConnectorMethod = "GetTaskStatus"

    def GetGetTaskStatus(self) -> DemoConnector:
        kkm = self.kkm
        # DocId задания
        kkm.DocumentId = self.documentId

        kkm.GetTaskStatus()
        if kkm.Ok:
            self._write(f"Имя устройства: {response_field(kkm, 'DeviceName')}")
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Дата и время постановки задания в обработку: {response_field(kkm, 'DateTime')}")
            self._write(f"Статус отправки: {response_field(kkm, 'SentToPrint')}")
            self._write(f"Позиция задания в очереди на момент запроса: {response_field(kkm, 'NumberInQueue')}")
            self._write(f"Размер очереди: {response_field(kkm, 'QueueSize')}")
            self._write(f"Идентификатор пула: {response_field(kkm, 'PoolId')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Тип чека: {response_field(kkm, 'TaskType')}")
            self._write(f"Фискальный признак чека: {response_field(kkm, 'FiscalSign')}")
            self._write(f"Название организации: {response_field(kkm, 'OrganizationInfo')}")
            self._write(f"Заводской номер ККТ: {response_field(kkm, 'DeviceSerialNumber')}")
            self._write(f"ИНН организации: {response_field(kkm, 'FnVatin')}")
            self._write(f"ФИО кассира: {response_field(kkm, 'CashierName')}")
            self._write(f"Регистрационный номер ККТ: {response_field(kkm, 'RnNumber')}")
            self._write(f"Фискальный накопитель: {response_field(kkm, 'FnSerialNumber')}")
            self._write(
                f"Адрес сайта уполномоченного органа (ФНС) в сети «Интернет»: {response_field(kkm, 'FnFnsUrl')}"
            )
            self._write(f"Наименование провайдера ОФД: {response_field(kkm, 'FnOfdName')}")
            self._write(f"ИНН провайдера ОФД: {response_field(kkm, 'FnOfdVatin')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
