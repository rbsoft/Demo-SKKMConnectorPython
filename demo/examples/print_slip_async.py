from __future__ import annotations

from demo.connector import DemoConnector
from demo.examples.sample import Sample
from demo.response_text import response_field


class PrintSlipAsync(Sample):
    GroupPath = "Работа с ККМ|Нефискальные чеки"
    Title = "Асинхронная печать нефискального документа"
    SortOrder = 1
    ConnectorMethod = "PrintSlipAsync"

    def PostPrintSlipAsync(self) -> DemoConnector:
        kkm = self.kkm
        # Имя ККТ:
        kkm.DeviceName = self.deviceName

        # Текст слипа целиком — строки нефискальной ленты с разметкой [center], [bold], [QR], [line]:
        kkm.TextForPrint = (
            "[center,bold]РБ-Софт: Сервер ККМ\n"
            "[center]Нефискальный документ\n"
            "[line]\n"
            "Обычная строка текста\n"
            "[QR,center]https://www.rbsoft.ru\n"
            "[center,small]Спасибо за покупку!"
        )
        kkm.PrintSlipAsync()
        if kkm.Ok:
            self._write(f"Идентификатор документа: {response_field(kkm, 'DocId')}")
        else:
            self._write(f"Код ошибки: {kkm.ErrorCode} {kkm.ErrorDescription}")
        return kkm
