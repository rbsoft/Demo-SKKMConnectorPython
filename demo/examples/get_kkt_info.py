from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import license_rows, response_field


class GetKktInfo(Sample):
    GroupPath = "Администрирование|ККТ"
    Title = "Информация о ККТ"
    SortOrder = 2
    ConnectorMethod = "GetKktInfo"

    def GetConnect(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName

        # Получаем данные ККТ:
        kkm.GetKktInfo()
        if kkm.Ok:
            self._write(f"Версия ФФД: {response_field(kkm, 'DeviceFfdVersion')}")
            self._write(f"Версия ФФД ФН: {response_field(kkm, 'DeviceFnFfdVersion')}")
            self._write(f"Часовая зона: {response_field(kkm, 'DeviceTimeZone')}")
            self._write(f"Фискальный режим: {response_field(kkm, 'DeviceIsFiscal')}")
            self._write(f"Ширина чековой ленты: {response_field(kkm, 'DeviceLineLength')}")
            self._write(f"Ширина чековой ленты в пикселях: {response_field(kkm, 'DeviceLineLengthPixels')}")
            self._write(f"Тип устройства: {response_field(kkm, 'DeviceClass')}")
            self._write(f"Заводской номер ККТ: {response_field(kkm, 'DeviceSerialNumber')}")
            self._write(f"Версия прошивки: {response_field(kkm, 'DeviceFirmwareVersion')}")
            self._write(f"Версия конфигурации прошивки устройства: {response_field(kkm, 'DeviceConfigurationVersion')}")
            for license in license_rows(kkm):
                self._write(
                    f"Лицензия: {license.Name} №{license.Number} с {license.ValidFrom} по {license.ValidUntil} версия {license.UnitVersion} {license.Description} активна: {license.IsActive}"
                )
            self._write(f"Тип драйвера: {response_field(kkm, 'DriverType')}")
            self._write(f"Версия драйвера: {response_field(kkm, 'DriverVendor')}")
            self._write(f"Данные поставщика: {response_field(kkm, 'DriverVersion')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
