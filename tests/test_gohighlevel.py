import json
import os
import unittest
from unittest.mock import patch

from src.integrations.gohighlevel import _contact_payload, upload_contacts


class GoHighLevelTests(unittest.TestCase):
    def test_payload_maps_standard_and_custom_fields(self):
        payload, unmapped = _contact_payload(
            {"First Name": "Ada", "eMail": "ada@example.com", "Business Name": "Example", "Relevancy": "High", "Tags": "youtube, warm"},
            {"Relevancy": "field-1"},
        )
        self.assertEqual(payload["firstName"], "Ada")
        self.assertEqual(payload["email"], "ada@example.com")
        self.assertEqual(payload["customFields"], [{"id": "field-1", "fieldValue": "High"}])
        self.assertEqual(payload["tags"], ["youtube", "warm"])
        self.assertEqual(unmapped, [])

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_configuration_is_explicit(self):
        with self.assertRaisesRegex(ValueError, "GHL_API_TOKEN"):
            upload_contacts([(2, {"Business Name": "Example"})])

    @patch("src.integrations.gohighlevel.urlopen")
    @patch.dict(os.environ, {"GHL_API_TOKEN": "token", "GHL_LOCATION_ID": "location", "GHL_UPLOAD_DETAILS_NOTE": "false"}, clear=True)
    def test_upsert_returns_contact_id(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps({"contact": {"id": "contact-1"}}).encode()
        results = upload_contacts([(2, {"Business Name": "Example", "eMail": "a@example.com"})])
        self.assertEqual(results[0].contact_id, "contact-1")
        self.assertEqual(urlopen.call_count, 1)


if __name__ == "__main__":
    unittest.main()
