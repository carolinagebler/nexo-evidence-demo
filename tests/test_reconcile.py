import unittest
from nexo_demo import InvalidRecordError, reconcile


def sample():
    return {
        "case_id": "SYNTHETIC-001",
        "events": [
            {"id": "ev-1", "kind": "filing", "date": "2026-11-10"},
            {"id": "ev-2", "kind": "hearing", "date": "2026-12-10"},
        ],
        "documents": [
            {"id": "doc-1", "event_id": "ev-1", "reported_date": "2026-11-10", "sha256": "a" * 64},
            {"id": "doc-2", "event_id": "ev-2", "reported_date": "2026-12-10", "sha256": "b" * 64},
        ],
    }


class ReconciliationTests(unittest.TestCase):
    def test_valid_records_match(self):
        result = reconcile(sample())
        self.assertEqual(2, len(result["matches"]))
        self.assertEqual([], result["review_flags"])

    def test_changed_date_flagged(self):
        data = sample()
        data["documents"][1]["reported_date"] = "2026-12-11"
        result = reconcile(data)
        self.assertEqual("date-mismatch", result["review_flags"][0]["code"])

    def test_unknown_event_flagged(self):
        data = sample()
        data["documents"][0]["event_id"] = "ev-missing"
        result = reconcile(data)
        self.assertEqual("unmatched-event", result["review_flags"][1]["code"])

    def test_missing_document_flagged(self):
        data = sample()
        data["documents"] = []
        result = reconcile(data)
        self.assertEqual(2, len(result["review_flags"]))
        self.assertTrue(all(f["code"] == "missing-document" for f in result["review_flags"]))

    def test_duplicate_content_flagged(self):
        data = sample()
        data["documents"][1]["sha256"] = "a" * 64
        result = reconcile(data)
        self.assertEqual("duplicate-content", result["review_flags"][0]["code"])

    def test_duplicate_event_rejected(self):
        data = sample()
        data["events"].append(dict(data["events"][0]))
        with self.assertRaises(InvalidRecordError):
            reconcile(data)

    def test_invalid_digest_rejected(self):
        data = sample()
        data["documents"][0]["sha256"] = "not-a-sha256"
        with self.assertRaises(InvalidRecordError):
            reconcile(data)


if __name__ == "__main__":
    unittest.main()
