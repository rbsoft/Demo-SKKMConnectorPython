"""Сокращённая запись позиций чека для демонстрационных примеров."""

from __future__ import annotations

import base64
import binascii
import re
from decimal import Decimal
from pathlib import Path

from rbsoftskkm import (
    BarcodeLine,
    ElectronicPayment,
    ElectronicPaymentMethod,
    FiscalLine,
    LineStyle,
    MeasureOfQuantity,
    PictureAlignment,
    PictureLine,
    SeparatorLine,
    SignCalculationObject,
    SignMethodCalculation,
    SkkmConnector,
    TextLine,
)


def example_picture(name: str) -> str:
    path = Path(__file__).resolve().parent / "resources" / "examples" / name
    return base64.b64encode(path.read_bytes()).decode("ascii")


def add_position(
    kkm: SkkmConnector,
    name: str,
    quantity: Decimal | int,
    price: Decimal | int,
    total: Decimal | int,
    tax: str,
    calculation_object: SignCalculationObject,
    calculation_method: SignMethodCalculation,
    measure: MeasureOfQuantity | None = None,
) -> FiscalLine:
    position = FiscalLine(
        Name=name,
        Quantity=Decimal(quantity),
        Price=Decimal(price),
        Sum=Decimal(total),
        Tax=tax,
        SignCalculationObject=calculation_object,
        SignMethodCalculation=calculation_method,
        MeasureOfQuantity=measure if measure is not None else MeasureOfQuantity.Piece,
        MeasurementUnit="шт",
    )
    kkm.Positions.append(position)
    return position


def add_barcode(kkm: SkkmConnector, kind: str, value: str, alignment: str = "center") -> None:
    barcode = BarcodeLine(Type=kind, Barcode=value, Alignment=alignment)
    if re.search(r"[A-Za-z]", value):
        try:
            base64.b64decode("".join(value.split()), validate=True)
        except (ValueError, binascii.Error):
            pass
        else:
            barcode.Barcode = ""
            barcode.ValueBase64 = value
    kkm.Positions.append(barcode)


def add_text(kkm: SkkmConnector, text: str, font: str = "Normal", alignment: str = "left") -> None:
    kkm.Positions.append(TextLine(Text=text, Font=font, Alignment=alignment))


def add_picture(kkm: SkkmConnector, value: str, alignment: PictureAlignment = PictureAlignment.Center) -> None:
    kkm.Positions.append(PictureLine(Value=value, Alignment=alignment))


def add_separator(kkm: SkkmConnector, style: LineStyle = LineStyle.Solid) -> None:
    kkm.Positions.append(SeparatorLine(LineStyle=style))


def add_electronic_payment(
    kkm: SkkmConnector,
    amount: Decimal | int,
    method: ElectronicPaymentMethod,
    identifiers: str,
    information: str,
) -> None:
    kkm.ElectronicPayments.append(ElectronicPayment(Decimal(amount), method, identifiers, information))
