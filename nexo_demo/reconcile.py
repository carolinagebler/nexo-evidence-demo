"""Deterministic reconciliation of synthetic docket events and document metadata.

This is a software demonstration. It does not access court services or
validate the authenticity or legal significance of any document.
"""

import re
from datetime import date


class InvalidRecordError(ValueError):
    """Raised when the input cannot be reconciled safely."""


def _required_text(row, field):
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise InvalidRecordError(f"Missing or invalid {field}")
    return value.strip()


def _iso_date(value):
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError) as exc:
        raise InvalidRecordError("Date must be YYYY-MM-DD") from exc


def reconcile(case_data):
    """Return deterministic matches and human-review flags for one fictional case.

    Events: id, kind, date. Documents: id, event_id, reported_date, sha256.
    No document is assumed to be authoritative just because it matches.
    """
    if not isinstance(case_data, dict):
        raise InvalidRecordError("Input must be an object")
    case_id = _required_text(case_data, "case_id")
    events = case_data.get("events")
    docs = case_data.get("documents")
    if not isinstance(events, list) or not isinstance(docs, list):
        raise InvalidRecordError("events and documents must be arrays")

    event_map = {}
    for event in events:
        if not isinstance(event, dict):
            raise InvalidRecordError("Event must be an object")
        event_id = _required_text(event, "id")
        if event_id in event_map:
            raise InvalidRecordError("Duplicate event ID")
        event_map[event_id] = {
            "id": event_id,
            "kind": _required_text(event, "kind"),
            "date": _iso_date(_required_text(event, "date")),
        }

    seen_doc_ids = set()
    seen_hashes = {}
    matches = []
    flags = []
    attached_event_ids = set()
    for document in docs:
        if not isinstance(document, dict):
            raise InvalidRecordError("Document must be an object")
        doc_id = _required_text(document, "id")
        if doc_id in seen_doc_ids:
            raise InvalidRecordError("Duplicate document ID")
        seen_doc_ids.add(doc_id)
        event_id = _required_text(document, "event_id")
        doc_date = _iso_date(_required_text(document, "reported_date"))
        digest = _required_text(document, "sha256").lower()
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise InvalidRecordError("sha256 must be 64 hexadecimal characters")
        if digest in seen_hashes:
            flags.append({"code": "duplicate-content", "document_id": doc_id,
                          "detail": f"Same digest as {seen_hashes[digest]}"})
        else:
            seen_hashes[digest] = doc_id
        if event_id not in event_map:
            flags.append({"code": "unmatched-event", "document_id": doc_id,
                          "detail": f"Unknown event {event_id}"})
            continue
        attached_event_ids.add(event_id)
        event = event_map[event_id]
        if doc_date != event["date"]:
            flags.append({"code": "date-mismatch", "document_id": doc_id,
                          "detail": f"Event {event_id}: {event['date']} vs {doc_date}"})
        else:
            matches.append({"event_id": event_id, "document_id": doc_id})

    for event_id in event_map:
        if event_id not in attached_event_ids:
            flags.append({"code": "missing-document", "document_id": "",
                          "detail": f"No document linked to event {event_id}"})
    flags.sort(key=lambda x: (x["code"], x["document_id"], x["detail"]))
    matches.sort(key=lambda x: (x["event_id"], x["document_id"]))
    return {"case_id": case_id, "matches": matches, "review_flags": flags}
