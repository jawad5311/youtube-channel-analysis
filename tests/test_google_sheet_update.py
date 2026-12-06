import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.integrations.google_sheet_update import update_matching_rows


class SheetTimestampTests(unittest.TestCase):
    @patch("src.integrations.google_sheet_update.datetime")
    @patch("src.integrations.google_sheet_update.load_or_refresh_columns")
    @patch("src.integrations.google_sheet_update.build")
    @patch("src.integrations.google_sheet_update.authorize")
    @patch("src.integrations.google_sheet_update.read_analysis")
    def test_matching_row_receives_local_export_time(self, read_analysis, authorize, build, refresh, clock):
        clock.now.return_value = datetime(2026, 11, 20, 14, 35, 12)
        headers = ["Business Name", "YouTube Channel Link", "Channel Category", "Subscribers", "Niche", "Country", "Channel Strengths", "Issues", "Analysis Date"]
        read_analysis.return_value = {"Business Name": "Example"}
        service = MagicMock()
        build.return_value = service
        values = service.spreadsheets.return_value.values.return_value
        values.get.return_value.execute.return_value = {"values": [headers, ["Example", "youtube.com/@example"]]}

        count = update_matching_rows("https://youtube.com/@example", "Sheet1", Path("run"), "sheet")

        self.assertEqual(count, 1)
        data = values.batchUpdate.call_args.kwargs["body"]["data"]
        self.assertIn({"range": "'Sheet1'!I2", "values": [["20 Nov, 26 - 14:35"]]}, data)
        clock.now.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
