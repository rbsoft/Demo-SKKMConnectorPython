from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field
from rbsoftskkm import Cashier


class ReportSettlement(Sample):
    GroupPath = "Работа с ККМ|Отчеты"
    Title = "Отчёт расчётов"
    SortOrder = 0
    ConnectorMethod = "ReportSettlement"

    def PostReportSettlement(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        kkm.ReportSettlement()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Время на сервере ККМ: {response_field(kkm, 'ServerTime')}")
            self._write(f"Адрес сайта уполномоченного органа(ФНС) в сети «Интернет»: {response_field(kkm, 'FnFnsUrl')}")
            self._write(f"Серийный номер фискального накопителя: {response_field(kkm, 'FnSerialNumber')}")
            self._write(f"Регистрационный номер ККТ: {response_field(kkm, 'RnNumber')}")
            self._write(f"Дата и время документа по часам ФН: {response_field(kkm, 'FiscalDatetime')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Количество кассовых чеков за смену: {response_field(kkm, 'NumberOfChecks')}")
            self._write(f"Количество общее ФД за смену: {response_field(kkm, 'NumberOfDocuments')}")
            self._write(f"Срок действия ключей фискального признака в днях: {response_field(kkm, 'ResourcesFn')}")
            self._write(f"Номер последнего фискального документа: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Номер последнего чека за смену: {response_field(kkm, 'ShiftClosingCheckNumber')}")
            self._write(f"Дата и время формирования фискального документа: {response_field(kkm, 'DateTime')}")
            self._write(f"Состояние смены: {response_field(kkm, 'ShiftState')}")
            self._write(f"Остаток наличных денежных средств в денежном ящике: {response_field(kkm, 'CashBalance')}")
            self._write(f"Срок действия ФН: {response_field(kkm, 'FnValidityDate')}")
            self._write(f"Количество непереданных документов: {response_field(kkm, 'BacklogDocumentsCounter')}")
            self._write(f"Номер первого непереданного документа: {response_field(kkm, 'BacklogDocumentFirstNumber')}")
            self._write(
                f"Дата и время первого из непереданных документов: {response_field(kkm, 'BacklogDocumentFirstDateTime')}"
            )
            self._write(f"Критическая ошибка ФН: {response_field(kkm, 'FnWarningsIsCriticalError')}")
            self._write(f"Память ФН переполнена: {response_field(kkm, 'FnWarningsIsMemoryOverflow')}")
            self._write(f"Требуется срочная замена ФН: {response_field(kkm, 'FnWarningsIsNeedReplacement')}")
            self._write(f"Превышено время ожидания ответа от ОФД: {response_field(kkm, 'FnWarningsIsOfdTimeout')}")
            self._write(f"Исчерпан ресурс ФН: {response_field(kkm, 'FnWarningsIsResourceExhausted')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
