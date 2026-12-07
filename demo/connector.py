"""Операции Сервера ККМ, необходимые демо поверх публичного Python SDK."""

from __future__ import annotations

from datetime import datetime
from threading import Event
from typing import Any
from uuid import uuid4

from httpx import Request

from rbsoftskkm import (
    CheckDocument,
    DeviceListResponse,
    FiscalLine,
    OperationListItem,
    RequestKmResult,
    ShiftListItem,
    SkkmConnector,
)
from rbsoftskkm.data import slip_text_parser
from rbsoftskkm.data.contracts.correction105_parameters import Correction105Parameters
from rbsoftskkm.data.contracts.request_km import RequestKm
from rbsoftskkm.data.contracts.request_km_parameters import RequestKmParameters
from rbsoftskkm.data.kkm_transport import CancelToken, KkmTransport, escape_data, fail_result
from rbsoftskkm.data.response_result import ResponseResult


class DemoTransport(KkmTransport):
    def _execute(self, request: Request, cancel: CancelToken | None) -> ResponseResult:
        if cancel is not None and cancel.cancelled:
            return fail_result(-3, "Запрос отменён")
        return super()._execute(request, cancel)


class DemoConnector(SkkmConnector):
    def __init__(self) -> None:
        super().__init__()
        self._http = DemoTransport()
        self._cancelled = Event()
        self.ProcessedFilter: bool | None = None
        self.ReportFrom: datetime | None = None
        self.ReportTo: datetime | None = None

    def Cancel(self) -> None:
        self._cancelled.set()
        super().Cancel()

    def _begin_call(self) -> CancelToken:
        token = super()._begin_call()
        if self._cancelled.is_set():
            token.cancel()
        return token

    def GetKktInfo(self) -> None:
        self.Connect()

    def GetStatus(self) -> None:
        super().GetStatus()
        if self.Ok and isinstance(self.LastResult, dict):
            code = self.LastResult.get("ErrorCode")
            if type(code) is int:
                self.ErrorCode = code

    def GetDeviceListByPool(self) -> None:
        self._get(f"kkt/list/byPool?pool={escape_data(self.PoolName)}")
        if isinstance(self.LastResult, list) and all(isinstance(name, str) for name in self.LastResult):
            self.Devices = [DeviceListResponse(DeviceName=name) for name in self.LastResult]
        else:
            self.Devices = self._read_result_list(DeviceListResponse)
        if self.Ok and not self.Devices:
            self.Ok = False
            self.ErrorCode = 400
            self.ErrorDescription = "Пул пустой, либо нет такого пула!"

    def GetOverall(self) -> None:
        self.GetOverAll()

    def GetOpenShiftResult(self) -> None:
        self.GetOpenShift()

    def GetCloseShiftResult(self) -> None:
        self.GetReportZ()

    def GetReportXResult(self) -> None:
        self.GetReportX()

    def GetReportSettlementResult(self) -> None:
        self.GetReportSettlement()

    def PrintCheckCopyLast(self) -> None:
        self._post(f"check/copy/last?{self._device_query}")

    def GetCloseShiftList(self) -> None:
        self._get_report_list("shift/z/list")

    def GetCashOutList(self) -> None:
        self._get_report_list("cashout/list")

    def GetCashInList(self) -> None:
        self._get_check_list("cashin/list")

    def GetCheckList(self) -> None:
        self._get_check_list("check/list")

    def GetOperationList(self) -> None:
        query = self._date_query(self.ReportFrom, self.ReportTo)
        self._get(f"operation/list?{query}" if query else "operation/list")
        self.Operations = self._read_result_list(OperationListItem)

    def _date_query(self, date_from: datetime | None, date_to: datetime | None) -> str:
        parameters = []
        if date_from is not None:
            parameters.append(f"from={date_from:%Y-%m-%d}")
        if date_to is not None:
            parameters.append(f"to={date_to:%Y-%m-%d}")
        return "&".join(parameters)

    def _list_query(self, extra_query: str | None = None) -> str:
        parameters = [self._device_query]
        dates = self._date_query(self.ReportFrom, self.ReportTo)
        if dates:
            parameters.append(dates)
        if self.ShiftNumber > 0:
            parameters.append(f"shift={self.ShiftNumber}")
        if self.ProcessedFilter is not None:
            parameters.append(f"isProcessed={str(self.ProcessedFilter).lower()}")
        if extra_query:
            parameters.append(extra_query)
        return "&".join(parameters)

    def _get_report_list(self, path: str, extra_query: str | None = None) -> None:
        self._get(f"{path}?{self._list_query(extra_query)}")
        self.Shifts = self._read_result_list(ShiftListItem)

    def _get_check_list(self, path: str) -> None:
        self._get(f"{path}?{self._list_query()}")
        self.Checks = self._read_result_list(CheckDocument)

    def PrintCheckCopy(self) -> None:
        if self.DocumentId.strip():
            self._post("check/copy", {"DeviceName": self.DeviceName, "DocId": self.DocumentId})
        else:
            self.PrintCheckCopyLast()

    def _correction105_body(self) -> Correction105Parameters:
        body = super()._correction105_body()
        body.DocId = self.DocumentId.strip() or None
        return body

    def RequestKM(self) -> None:
        self.RequestKmGuid = str(uuid4())
        self._post(
            "marking/km/request",
            RequestKmParameters(
                DeviceName=self.DeviceName,
                RequestKM=RequestKm(
                    Guid=self.RequestKmGuid,
                    NotSendToServer=self.NotSendToServer,
                    WaitForResult=self.WaitForResult,
                    MarkingCode=self.MarkingCode,
                    PlannedStatus=int(self.PlannedStatus),
                    Quantity=self.MarkingQuantity,
                    MeasureOfQuantity=int(self.MeasureOfQuantity),
                    FractionalQuantityNumerator=self.FractionalQuantityNumerator,
                    FractionalQuantityDenominator=self.FractionalQuantityDenominator,
                ),
            ),
        )
        self.MarkingCheck = self._read_result(RequestKmResult)
        if isinstance(self.LastResult, dict):
            code = self.LastResult.get("Code")
            if isinstance(code, int):
                self.ErrorCode = code
            description = self.LastResult.get("Description")
            if isinstance(description, str):
                self.ErrorDescription = description

    def _slip_document(self) -> dict[str, Any]:
        positions = slip_text_parser.Parse(self.TextForPrint) if self.TextForPrint else []
        extra = self._to_api_positions(position for position in self.Positions if not isinstance(position, FiscalLine))
        return {"DeviceName": self.DeviceName, "Positions": [*positions, *extra]}

    def PrintSlip(self) -> None:
        self._post("slip", self._slip_document())

    def PrintSlipAsync(self) -> None:
        self._post("slip/async", self._slip_document())
