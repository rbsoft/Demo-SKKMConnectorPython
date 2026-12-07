from datetime import datetime
from unittest import TestCase
from unittest.mock import patch

from demo.connection_settings import ConnectionSettings
from demo.connector import DemoConnector
from demo.examples.request_km import RequestKM
from demo.ui.example_host import from_class


class DemoConnectorTests(TestCase):
    def test_empty_dates_and_processing_filter_are_omitted(self) -> None:
        with DemoConnector() as connector:
            connector.DeviceName = "Main KKT"
            with patch.object(connector, "_get") as get:
                connector.GetCloseShiftList()
            get.assert_called_once_with("shift/z/list?device=Main%20KKT")

    def test_explicit_false_and_one_date_are_sent(self) -> None:
        with DemoConnector() as connector:
            connector.DeviceName = "Emu"
            connector.ReportTo = datetime(2026, 12, 6)
            connector.ProcessedFilter = False
            connector.ShiftNumber = 4
            with patch.object(connector, "_get") as get:
                connector.GetCheckList()
            get.assert_called_once_with("check/list?device=Emu&to=2026-12-06&shift=4&isProcessed=false")

    def test_last_check_copy_does_not_use_document_id(self) -> None:
        with DemoConnector() as connector:
            connector.DeviceName = "Emu"
            connector.DocumentId = "doc-123"
            with patch.object(connector, "_post") as post:
                connector.PrintCheckCopyLast()
                connector.PrintCheckCopy()
            self.assertEqual(
                [call.args for call in post.call_args_list],
                [("check/copy/last?device=Emu",), ("check/copy", {"DeviceName": "Emu", "DocId": "doc-123"})],
            )

    def test_request_km_shows_guid_without_requiring_it(self) -> None:
        item = from_class(RequestKM)
        self.assertIn("guid", item.Fields)
        self.assertEqual(ConnectionSettings().try_read(item.NeedDocumentId, item.Fields, item.Instance.GuidOptional), "")

    def test_correction105_can_reprint_by_explicit_document_id(self) -> None:
        with DemoConnector() as connector:
            self.assertIsNone(connector._correction105_body().DocId)
            connector.DocumentId = "doc-123"
            self.assertEqual(connector._correction105_body().DocId, "doc-123")

    def test_cancel_before_request_does_not_open_connection(self) -> None:
        with DemoConnector() as connector, patch.object(connector._http, "_ensure_client") as client:
            connector.Cancel()
            connector.PrintCheckCopyLast()
            self.assertEqual(connector.ErrorCode, -3)
            client.return_value.send.assert_not_called()
