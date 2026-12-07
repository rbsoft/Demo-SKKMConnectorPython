"""Ответ сервера в том же виде, что приходит по HTTP."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any

from demo.report_descriptions import REPORT_DESCRIPTIONS
from rbsoftskkm import (
    AgentType,
    CheckTimeZone,
    CheckType,
    DeviceType,
    ElectronicPaymentMethod,
    KktLicense,
    KmConfirmationType,
    LineStyle,
    MarkingPlannedStatus,
    MeasureOfQuantity,
    ShiftState,
    SignCalculationObject,
    SignMethodCalculation,
    SkkmConnector,
    TaxSystem,
)
from rbsoftskkm.data import json_codec


def format_response(kkm: SkkmConnector) -> str:
    envelope: dict[str, Any] = {}
    if kkm.LastResult is not None:
        envelope["Result"] = kkm.LastResult
    envelope["Code"] = kkm.ErrorCode
    envelope["Description"] = kkm.ErrorDescription
    envelope["Success"] = kkm.Ok
    return json_codec.dumps(envelope)


def lookup(value: Any, path: str) -> Any:
    for name in path.split("."):
        if not isinstance(value, dict):
            return None
        value = next((item for key, item in value.items() if key.casefold() == name.casefold()), None)
    return value


# Служба печати возвращает разные структуры для онлайн-запроса и сохранённого документа.
RESULT_PATHS = {
    "Product": ("product",),
    "ServerVersion": ("ServerVersion", "version"),
    "DocId": ("DocId",),
    "ServerTime": ("datetime", "Date", "ComputerTime", "Status.ComputerTime"),
    "FiscalDatetime": ("FiscalDatetime", "FiscalDate", "OutputParameters.DateTime"),
    "DateTime": ("OutputParameters.DateTime", "Date"),
    "DeviceTime": ("DeviceTime", "Status.DeviceTime"),
    "OpenShiftDate": ("OpenShiftTime", "Status.OpenShiftTime"),
    "FnFnsUrl": ("FnsUrl", "DocumentHeader.FnsUrl", "Fn.FnsUrl"),
    "FnSerialNumber": ("FnNumber", "DocumentHeader.Fn", "Fn.SerialNumber", "Fn"),
    "RnNumber": ("RnNumber", "DocumentHeader.RnNumber", "Fn.RnNumber"),
    "FnVatin": ("DocumentHeader.Vatin", "Fn.Vatin"),
    "FnOfdName": ("DocumentHeader.OfdOrganizationName", "Fn.Ofd.Name"),
    "FnOfdVatin": ("DocumentHeader.OfdVatin", "Fn.Ofd.Vatin"),
    "FnSaleAddress": ("SaleAddress", "Fn.SaleAddress"),
    "FnSaleLocation": ("SaleLocation", "Fn.SaleLocation"),
    "FnValidityDate": ("OutputParameters.FnValidityDate", "Fn.ValidityDate"),
    "OrganizationInfo": ("DocumentHeader.OrganizationInfo", "Fn.OrganizationName"),
    "FnFFDVersion": ("FfdVersion",),
    "ShiftNumber": ("ShiftNumber", "OutputParameters.ShiftNumber", "Status.ShiftNumber"),
    "CheckNumber": ("FiscalNumber", "DocNumber", "CheckNumber", "OutputParameters.CheckNumber"),
    "CheckNumberInShift": ("DocNumberInShift", "OutputParameters.NumberOfChecks"),
    "LastCheckNumber": ("OutputParameters.CheckNumber",),
    "NumberOfChecks": ("OutputParameters.NumberOfChecks",),
    "NumberOfDocuments": ("OutputParameters.NumberOfDocuments",),
    "DocumentsCounter": ("OutputParameters.DocumentsCounter",),
    "ShiftClosingCheckNumber": ("OutputParameters.ShiftClosingCheckNumber",),
    "ResourcesFn": ("OutputParameters.ResourcesFn",),
    "CashBalance": ("OutputParameters.CashBalance", "CashDrawer.Sum", "CashSum", "Sum"),
    "CashAmount": ("Sum", "CashDrawer.Sum"),
    "ShiftIncomeCount": ("ShiftIncome.Count", "ShiftTotal.ShiftIncome.Count"),
    "ShiftIncomeSum": ("ShiftIncome.Sum", "ShiftTotal.ShiftIncome.Sum"),
    "ShiftOutcomeCount": ("ShiftOutcome.Count", "ShiftTotal.ShiftOutcome.Count"),
    "ShiftOutcomeSum": ("ShiftOutcome.Sum", "ShiftTotal.ShiftOutcome.Sum"),
    "BacklogDocumentsCounter": ("Backlog.DocumentsCounter", "OutputParameters.Backlog.DocumentsCounter"),
    "BacklogDocumentFirstNumber": ("Backlog.DocumentFirstNumber", "OutputParameters.Backlog.DocumentFirstNumber"),
    "BacklogDocumentFirstDateTime": ("Backlog.DocumentFirstDateTime", "OutputParameters.Backlog.DocumentFirstDateTime"),
    "CashierName": ("CashierName", "DocumentHeader.Cashier"),
    "CashierVatin": ("CashierVatin",),
    "TaxVariant": ("TaxType", "TaxVariant"),
    "Cash": ("Payments.Cash",),
    "ElectronicPayment": ("Payments.Electronic", "Payments.ElectronicPayment"),
    "AdvancePayment": ("Payments.PrePaid", "Payments.AdvancePayment"),
    "Credit": ("Payments.Credit",),
    "CashProvision": ("Payments.Barter", "Payments.CashProvision"),
    "IsElectronically": ("Electronically",),
    "Guid": ("Guid",),
    "KmResult": ("Result",),
    "ShiftState": ("ShiftState", "OutputParameters.ShiftState"),
    "NonZeroSum": ("Counters.Sales.Sum",),
    "DeviceSerialNumber": ("Device.SerialNumber", "DeviceInfo.SerialNumber", "DocumentHeader.SerialNumber"),
}

for _name in ("Type", "Version", "Vendor"):
    RESULT_PATHS["Driver" + _name] = ("Driver." + _name,)
for _name in ("Type", "Description", "Date", "Number"):
    RESULT_PATHS["CorrectionData" + _name] = ("CorrectionData." + _name,)
for _name in ("CriticalError", "MemoryOverflow", "NeedReplacement", "OfdTimeout", "ResourceExhausted"):
    RESULT_PATHS["FnWarningsIs" + _name] = ("Warnings." + _name, "OutputParameters.FnWarnings." + _name)
for _name in (
    "Model",
    "SerialNumber",
    "FirmwareVersion",
    "ConfigurationVersion",
    "FfdVersion",
    "FnFfdVersion",
    "Class",
    "TimeZone",
    "IsFiscal",
    "LineLength",
    "LineLengthPixels",
):
    _key = "DeviceClass" if _name == "Class" else _name
    RESULT_PATHS.setdefault("Device" + _name, ("Device." + _key, "DeviceInfo." + _key, "Status." + _key, _key))

BOOLEAN_RESULTS = {
    "Checking",
    "CheckingResult",
    "DeviceIsFiscal",
    "FormatChecking",
    "IsmConnected",
    "KmResult",
    "IsCheckPaperPresent",
    "IsControlPaperPresent",
    "IsDrawerOpened",
    "IsElectronically",
    "IsFnError",
    "IsFnPresent",
    "IsIsmDisconnected",
    "IsOfdDisconnected",
    "IsProcessed",
    "IsShiftExpired",
    "IsShiftOpened",
}
DATE_RESULTS = {
    "ServerTime",
    "FiscalDatetime",
    "DeviceTime",
    "DateTime",
    "OpenShiftDate",
    "BacklogDocumentFirstDateTime",
    "CorrectionDataDate",
}
ENUM_RESULTS: dict[str, type[Enum]] = {
    "DeviceTimeZone": CheckTimeZone,
    "ShiftState": ShiftState,
    "TaskType": CheckType,
    "TaxVariant": TaxSystem,
}
REPORT_ENUMS: dict[str, type[Enum]] = {
    "agentsign": AgentType,
    "confirmationtype": KmConfirmationType,
    "driver": DeviceType,
    "linestyle": LineStyle,
    "measureofquantity": MeasureOfQuantity,
    "paymentmethod": ElectronicPaymentMethod,
    "paymenttype": CheckType,
    "plannedstatus": MarkingPlannedStatus,
    "shiftstate": ShiftState,
    "signcalculationobject": SignCalculationObject,
    "signmethodcalculation": SignMethodCalculation,
    "signsubjectcalculationagent": AgentType,
    "tasktype": CheckType,
    "taxtype": TaxSystem,
    "taxvariant": TaxSystem,
    "timezone": CheckTimeZone,
}


def enum_value(enum: type[Enum] | None, value: Any) -> Any:
    if enum is not None and type(value) is int:
        try:
            return enum(value).name
        except ValueError:
            pass
    return value


def date_text(value: Any, fallback: str = "") -> str:
    if value is None or value == "":
        return fallback
    parsed = json_codec.parse_datetime(str(value))
    return parsed.strftime("%d.%m.%Y %H:%M:%S") if isinstance(parsed, datetime) else str(value)


def response_field(kkm: SkkmConnector, name: str) -> Any:
    result = kkm.LastResult
    for path in RESULT_PATHS.get(name, (name, f"Status.{name}")):
        value = lookup(result, path)
        if value is not None:
            break
    else:
        value = None
        if name == "ShiftState" and lookup(result, "IsShiftOpened") is not None:
            return (
                "Expired"
                if lookup(result, "IsShiftExpired")
                else "Opened"
                if lookup(result, "IsShiftOpened")
                else "Closed"
            )
        if name == "DocId":
            value = kkm.DocumentId
        elif name == "Guid":
            value = kkm.RequestKmGuid
        elif name == "FiscalSign":
            value = kkm.FiscalSign
        elif name in BOOLEAN_RESULTS or name.startswith("FnWarningsIs"):
            value = False
        elif name.startswith(("Cash", "ShiftIncome", "ShiftOutcome")) and not name.startswith("Cashier"):
            value = getattr(kkm, name, 0)
        elif name in {"DeviceName", "TerminalId", "CheckNumber", "ShiftNumber", "NonZeroSum"}:
            value = getattr(kkm, name, "")
        elif name.startswith("CorrectionData") and kkm.CorrectionData is not None:
            value = getattr(kkm.CorrectionData, name.removeprefix("CorrectionData"), None)
    if name in DATE_RESULTS:
        return date_text(value)
    if name == "CodeMarkInfo":
        return value
    if name == "FnSerialNumber" and isinstance(value, dict):
        value = lookup(value, "SerialNumber")
    return enum_value(ENUM_RESULTS.get(name), "" if value is None else value)


@dataclass
class ReportRow:
    Key: str
    Value: str = ""
    Description: str = ""


QUEUE_FIELDS = (
    ("DocId", "Идентификатор документа"),
    ("DocState", "Код состояния документа"),
    ("QueueState", "Код состояния очереди"),
    ("NumberInQueue", "Позиция задания в очереди на момент запроса"),
    ("ResultCode", "Код результата"),
    ("ResultDescription", "Описание результата"),
    ("Date", "Дата и время последнего изменения статуса задачи"),
    ("FiscalSign", "Фискальный признак документа"),
    ("PrintStatusDescription", "Описание текущего этапа обработки задания"),
)


def report_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (bool, dict, list)):
        return json_codec.dumps(value, indent=0).replace("\n", "")
    return str(value)


def report_row(key: str, value: Any) -> ReportRow:
    leaf = key.rsplit(" ", 1)[-1].casefold()
    return ReportRow(key, report_text(enum_value(REPORT_ENUMS.get(leaf), value)), REPORT_DESCRIPTIONS.get(leaf, ""))


def flatten_report(result: Any, key: str = "") -> Iterator[ReportRow]:
    if isinstance(result, dict):
        for name, value in result.items():
            yield from flatten_report(value, f"{key} {name}".lstrip())
    elif isinstance(result, list):
        for index, value in enumerate(result):
            yield from flatten_report(value, f"{key} [{index}]".lstrip())
    elif key:
        yield report_row(key, result)


def report_rows(kkm: SkkmConnector, method: str) -> Iterator[ReportRow]:
    result = kkm.LastResult
    if method == "GetQueueTask":
        for name, description in QUEUE_FIELDS:
            value = lookup(result, name)
            yield ReportRow(name, date_text(value) if name == "Date" else report_text(value), description)
    elif method in {"GetCheckList", "GetCorrection105List", "GetCorrection120List"} and isinstance(result, list):
        for number, check in enumerate(result, start=1):
            yield ReportRow(f"Чек {number}")
            if isinstance(check, dict):
                for name, value in check.items():
                    yield report_row(name, value)
    else:
        yield from flatten_report(result)


def license_rows(kkm: SkkmConnector) -> list[KktLicense]:
    licenses = lookup(kkm.LastResult, "Device.KktLicenses")
    return (
        [json_codec.from_json(KktLicense, license) for license in licenses if isinstance(license, dict)]
        if isinstance(licenses, list)
        else []
    )


@dataclass
class CounterRow:
    Operation: str
    Count: Any
    Sum: Any
    SalesCorrectionCount: Any
    SalesCorrectionSum: Any
    Cash: Any
    Electronically: Any
    Prepaid: Any
    Credit: Any
    Barter: Any
    DiscountSum: Any
    DiscountCount: Any
    AddingSum: Any
    AddingCount: Any


def counter_rows(kkm: SkkmConnector) -> Iterator[CounterRow]:
    counters = lookup(kkm.LastResult, "Counters")
    if counters is None:
        counters = lookup(kkm.LastResult, "OverallTotals.Counters")
    for key, label in (
        ("Sales", "Приход"),
        ("SalesReturn", "Возврат прихода"),
        ("Purchases", "Расход"),
        ("PurchasesReturn", "Возврат расхода"),
    ):
        data = lookup(counters, key)
        correction = lookup(counters, key + "Correction")
        if data is None and correction is None:
            continue
        discount = lookup(correction, "Discount") or lookup(data, "Discount")
        adding = lookup(correction, "Adding") or lookup(data, "Adding")
        payments = lookup(data, "Payments")
        yield CounterRow(
            label,
            lookup(data, "Count") or 0,
            lookup(data, "Sum") or 0,
            lookup(correction, "Count") or 0,
            lookup(correction, "Sum") or 0,
            lookup(payments, "Cash") or 0,
            lookup(payments, "Electronically") or 0,
            lookup(payments, "Prepaid") or 0,
            lookup(payments, "Credit") or 0,
            lookup(payments, "Barter") or 0,
            lookup(discount, "Sum") or 0,
            lookup(discount, "Count") or 0,
            lookup(adding, "Sum") or 0,
            lookup(adding, "Count") or 0,
        )
