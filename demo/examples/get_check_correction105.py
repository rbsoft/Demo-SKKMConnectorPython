from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class GetCheckCorrection105(Sample):
    GroupPath = "Работа с ККМ|Корректировочные чеки|Корректировки ФФД 1.0.5"
    Title = "Получение чека коррекции 1.0.5"
    NeedDocumentId = True
    ConnectorMethod = "GetCorrection105"

    def GetCheckCorrection105ById(self) -> DemoConnector:
        kkm = self.kkm
        # DocId чека коррекции:
        kkm.DocumentId = self.documentId
        kkm.GetCorrection105()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Тип документа (чека): {response_field(kkm, 'TaskType')}")
            self._write(f"Время на сервере ККМ: {response_field(kkm, 'ServerTime')}")
            self._write(f"Дата и время документа по часам ФН: {response_field(kkm, 'FiscalDatetime')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Номер чека за смену: {response_field(kkm, 'CheckNumberInShift')}")
            self._write(f"Фискальный признак чека: {response_field(kkm, 'FiscalSign')}")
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
            self._write(f"ИНН кассира: {response_field(kkm, 'CashierVatin')}")
            self._write(f"Имя устройства: {response_field(kkm, 'DeviceName')}")
            self._write(f"Идентификатор рабочего места (терминала): {response_field(kkm, 'TerminalId')}")
            self._write(f"Идентификатор пула: {response_field(kkm, 'PoolId')}")
            self._write(f"Код результата: {response_field(kkm, 'ResultCode')}")
            self._write(f"Описание результата: {response_field(kkm, 'ResultDescription')}")
            self._write(f"Признак успешного завершения операции: {response_field(kkm, 'IsProcessed')}")
            self._write(f"Версия Сервера ККМ: {response_field(kkm, 'ServerVersion')}")
            self._write(f"Признак электронного чека (без печати на бумаге): {response_field(kkm, 'IsElectronically')}")
            self._write(f"Система налогообложения: {response_field(kkm, 'TaxVariant')}")
            self._write(f"Сумма оплаты наличными: {response_field(kkm, 'Cash')}")
            self._write(f"Сумма оплаты безналичными: {response_field(kkm, 'ElectronicPayment')}")
            self._write(f"Сумма оплаты авансом: {response_field(kkm, 'AdvancePayment')}")
            self._write(f"Сумма оплаты в кредит: {response_field(kkm, 'Credit')}")
            self._write(f"Сумма оплаты встречным предоставлением: {response_field(kkm, 'CashProvision')}")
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
            self._write(f"Тип корректировки: {response_field(kkm, 'CorrectionDataType')}")
            self._write(f"Описание (основание) коррекции: {response_field(kkm, 'CorrectionDataDescription')}")
            self._write(f"Дата совершения корректируемого расчёта: {response_field(kkm, 'CorrectionDataDate')}")
            self._write(f"Номер предписания налогового органа: {response_field(kkm, 'CorrectionDataNumber')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
