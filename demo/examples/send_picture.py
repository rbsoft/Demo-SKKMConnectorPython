from __future__ import annotations

from base64 import b64encode
from pathlib import Path

from demo.examples.sample import Sample
from rbsoftskkm import Cashier, PictureAlignment, SkkmConnector


class SendPicture(Sample):
    GroupPath = "Работа с ККМ|Нефискальные чеки|Работа с картинками"
    Title = "Загрузить картинку"
    SortOrder = 0

    def PostSendPicture(self) -> SkkmConnector:
        kkm = self.kkm
        kkm.DeviceName = self.deviceName
        kkm.Cashier = Cashier(Name=self.cashierName, Vatin=self.cashierVatin)
        image = Path(self.filePath)
        if image.suffix.lower() not in {".bmp", ".png"}:
            raise ValueError("Выберите картинку в формате BMP или PNG.")
        kkm.PictureName = image.name
        kkm.PictureAlignment = PictureAlignment.Center
        kkm.PictureBase64 = b64encode(image.read_bytes()).decode("ascii")
        kkm.SendPicture()

        return kkm
