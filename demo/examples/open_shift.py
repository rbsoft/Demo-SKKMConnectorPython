from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field
from rbsoftskkm import Cashier


class OpenShift(Sample):
    GroupPath = "Работа с ККМ|Кассовые смены"
    Title = "Открыть смену"
    SortOrder = 0
    ConnectorMethod = "OpenShift"

    def PostOpenShift(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        kkm.OpenShift()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
            self._write(f"Адрес сайта уполномоченного органа(ФНС) в сети «Интернет»: {response_field(kkm, 'FnFnsUrl')}")
            self._write(f"Серийный номер фискального накопителя: {response_field(kkm, 'FnSerialNumber')}")
            self._write(f"Регистрационный номер ККТ: {response_field(kkm, 'RnNumber')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Время на сервере ККМ: {response_field(kkm, 'ServerTime')}")
            self._write(f"Дата и время документа по часам ФН: {response_field(kkm, 'FiscalDatetime')}")
            self._write(f"Версия ФФД: {response_field(kkm, 'DeviceFfdVersion')}")
            self._write(f"Версия ФФД ФН: {response_field(kkm, 'DeviceFnFfdVersion')}")
            self._write(f"Часовая зона: {response_field(kkm, 'DeviceTimeZone')}")
            self._write(f"Фискальный режим: {response_field(kkm, 'DeviceIsFiscal')}")
            self._write(f"Ширина чековой ленты: {response_field(kkm, 'DeviceLineLength')}")
            self._write(f"Ширина чековой ленты в пикселях: {response_field(kkm, 'DeviceLineLengthPixels')}")
            self._write(f"Тип устройства: {response_field(kkm, 'DeviceClass')}")
            self._write(f"Название модели ККТ: {response_field(kkm, 'DeviceModel')}")
            self._write(f"Заводской номер ККТ: {response_field(kkm, 'DeviceSerialNumber')}")
            self._write(f"Версия прошивки: {response_field(kkm, 'DeviceFirmwareVersion')}")
            self._write(f"Версия конфигурации прошивки устройства: {response_field(kkm, 'DeviceConfigurationVersion')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
