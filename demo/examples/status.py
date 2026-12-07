from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class Status(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Статус ККМ"
    SortOrder = 7
    ConnectorMethod = "GetStatus"

    def GetStatus(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName
        kkm.GetStatus()
        if kkm.Ok:
            self._write(f"Фискальный режим: {response_field(kkm, 'DeviceIsFiscal')}")
            self._write(f"Не доступна информационная система маркировки: {response_field(kkm, 'IsIsmDisconnected')}")
            self._write(
                f"Не доступен оператор информационной системы маркировки, оператор фискальных данн: {response_field(kkm, 'IsOfdDisconnected')}"
            )
            self._write(f"Находится ли фискальный накопитель в состоянии ошибки: {response_field(kkm, 'IsFnError')}")
            self._write(f"Номер чека: {response_field(kkm, 'CheckNumber')}")
            self._write(f"Сумма выручки: {response_field(kkm, 'TotalSum')}")
            self._write(f"Время открытия кассовой смены: {response_field(kkm, 'OpenShiftDate')}")
            self._write(f"Смена открыта: {response_field(kkm, 'IsShiftOpened')}")
            self._write(f"Смена истекла: {response_field(kkm, 'IsShiftExpired')}")
            self._write(f"Код ошибки: {kkm.ErrorCode}")
            self._write(f"Описание ошибки устройства по данным драйвера: {response_field(kkm, 'ErrorCodeDescription')}")
            self._write(f"Ширина чековой ленты в символах: {response_field(kkm, 'DeviceLineLength')}")
            self._write(f"Статус лицензии Сервера ККМ: {response_field(kkm, 'LicenseStatus')}")
            self._write(f"Состояние смены: {response_field(kkm, 'ShiftState')}")
            self._write(f"Сумма наличных в денежном ящике: {response_field(kkm, 'CashBalance')}")
            self._write(f"Номер смены: {response_field(kkm, 'ShiftNumber')}")
            self._write(f"Присутствует ли фискальный накопитель: {response_field(kkm, 'IsFnPresent')}")
            self._write(f"Открыт денежный ящик: {response_field(kkm, 'IsDrawerOpened')}")
            self._write(f"Наличие чековой ленты: {response_field(kkm, 'IsCheckPaperPresent')}")
            self._write(f"Наличие контрольной ленты: {response_field(kkm, 'IsControlPaperPresent')}")
            self._write(f"Критическая ошибка ФН: {response_field(kkm, 'FnWarningsIsCriticalError')}")
            self._write(f"Память ФН переполнена: {response_field(kkm, 'FnWarningsIsMemoryOverflow')}")
            self._write(f"Исчерпан ресурс ФН: {response_field(kkm, 'FnWarningsIsResourceExhausted')}")
            self._write(f"Требуется срочная замена ФН: {response_field(kkm, 'FnWarningsIsNeedReplacement')}")
            self._write(f"Превышено время ожидания ответа от ОФД: {response_field(kkm, 'FnWarningsIsOfdTimeout')}")
            self._write(f"Время получения данных, время на Сервере ККМ: {response_field(kkm, 'ServerTime')}")
            self._write(f"Время в часах устройства: {response_field(kkm, 'DeviceTime')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
