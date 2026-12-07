from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class GetReportX(Sample):
    GroupPath = "Работа с ККМ|Кассовые смены"
    Title = "Результат X-отчёта"
    NeedDocumentId = True
    SortOrder = 10
    ConnectorMethod = "GetReportXResult"

    def GetGetReportX(self) -> DemoConnector:
        kkm = self.kkm
        # Идентификатор документа X-отчёта:
        kkm.DocumentId = self.documentId
        kkm.GetReportXResult()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Тип документа (чека): {response_field(kkm, 'TaskType')}")
            self._write(f"Время на сервере ККМ: {response_field(kkm, 'ServerTime')}")
            self._write(f"Дата и время документа по часам ФН: {response_field(kkm, 'FiscalDatetime')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Номер чека за смену: {response_field(kkm, 'CheckNumberInShift')}")
            self._write(f"Серийный номер фискального накопителя: {response_field(kkm, 'FnSerialNumber')}")
            self._write(f"Версия ФФД документа: {response_field(kkm, 'FnFFDVersion')}")
            self._write(f"Адрес проведения расчётов: {response_field(kkm, 'FnSaleAddress')}")
            self._write(f"Место проведения расчётов: {response_field(kkm, 'FnSaleLocation')}")
            self._write(f"Организация: {response_field(kkm, 'OrganizationInfo')}")
            self._write(f"ИНН организации: {response_field(kkm, 'FnVatin')}")
            self._write(f"Регистрационный номер ККТ: {response_field(kkm, 'RnNumber')}")
            self._write(
                f"Адрес сайта уполномоченного органа (ФНС) в сети «Интернет»: {response_field(kkm, 'FnFnsUrl')}"
            )
            self._write(f"Наименование провайдера ОФД: {response_field(kkm, 'FnOfdName')}")
            self._write(f"ИНН провайдера ОФД: {response_field(kkm, 'FnOfdVatin')}")
            self._write(f"ФИО кассира: {response_field(kkm, 'CashierName')}")
            self._write(f"Имя устройства: {response_field(kkm, 'DeviceName')}")
            self._write(f"Идентификатор рабочего места (терминала): {response_field(kkm, 'TerminalId')}")
            self._write(f"Идентификатор пула: {response_field(kkm, 'PoolId')}")
            self._write(f"Код результата: {response_field(kkm, 'ResultCode')}")
            self._write(f"Описание результата: {response_field(kkm, 'ResultDescription')}")
            self._write(f"Признак успешного завершения операции: {response_field(kkm, 'IsProcessed')}")
            self._write(f"Версия Сервера ККМ: {response_field(kkm, 'ServerVersion')}")
            self._write(f"Название модели ККТ: {response_field(kkm, 'DeviceModel')}")
            self._write(f"Заводской номер ККТ: {response_field(kkm, 'DeviceSerialNumber')}")
            self._write(f"Версия прошивки: {response_field(kkm, 'DeviceFirmwareVersion')}")
            self._write(f"Версия конфигурации прошивки устройства: {response_field(kkm, 'DeviceConfigurationVersion')}")
            self._write(f"Версия ФФД ККТ: {response_field(kkm, 'DeviceFfdVersion')}")
            self._write(f"Версия ФФД ФН: {response_field(kkm, 'DeviceFnFfdVersion')}")
            self._write(f"Тип устройства: {response_field(kkm, 'DeviceClass')}")
            self._write(f"Часовая зона ККТ: {response_field(kkm, 'DeviceTimeZone')}")
            self._write(f"Фискальный режим: {response_field(kkm, 'DeviceIsFiscal')}")
            self._write(f"Ширина строки чека (в символах): {response_field(kkm, 'DeviceLineLength')}")
            self._write(f"Ширина строки чека (в пикселях): {response_field(kkm, 'DeviceLineLengthPixels')}")
            self._write(f"Состояние смены: {response_field(kkm, 'ShiftState')}")
            self._write(f"Количество кассовых чеков за смену: {response_field(kkm, 'NumberOfChecks')}")
            self._write(f"Количество общее ФД за смену: {response_field(kkm, 'NumberOfDocuments')}")
            self._write(f"Срок действия ключей фискального признака в днях: {response_field(kkm, 'ResourcesFn')}")
            self._write(f"Номер последнего фискального документа: {response_field(kkm, 'LastCheckNumber')}")
            self._write(f"Номер последнего чека за смену: {response_field(kkm, 'ShiftClosingCheckNumber')}")
            self._write(f"Дата и время формирования фискального документа: {response_field(kkm, 'DateTime')}")
            self._write(f"Остаток наличных денежных средств в денежном ящике: {response_field(kkm, 'CashBalance')}")
            self._write(f"Срок действия ФН: {response_field(kkm, 'FnValidityDate')}")
            self._write(
                f"Количество чеков и чеков коррекции со всеми признаками расчётов: {response_field(kkm, 'DocumentsCounter')}"
            )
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
