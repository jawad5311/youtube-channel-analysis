"""GoHighLevel contact upsert for rows exported from the lead sheet."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class GoHighLevelConfigError(ValueError):
    """Raised when the CRM integration has not been configured."""


@dataclass(frozen=True)
class UploadResult:
    row_number: int
    contact_id: str | None


STANDARD_FIELDS = {
    "First Name": "firstName",
    "Last Name": "lastName",
    "eMail": "email",
    "Phone": "phone",
    "Website": "website",
    "Country": "country",
    "Business Name": "companyName",
    "Lead Source": "source",
}
COUNTRY_CODES = {
    "United States": "US", "UK": "GB", "United Kingdom": "GB", "Canada": "CA",
    "Australia": "AU", "Germany": "DE", "India": "IN", "Pakistan": "PK",
    "New Zealand": "NZ", "United Arab Emirates": "AE", "South Korea": "KR",
}


def _truthy(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _custom_field_map() -> dict[str, str]:
    raw = os.environ.get("GHL_CUSTOM_FIELD_MAP", "{}").strip()
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise GoHighLevelConfigError("GHL_CUSTOM_FIELD_MAP must be valid JSON.") from exc
    if not isinstance(value, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in value.items()):
        raise GoHighLevelConfigError("GHL_CUSTOM_FIELD_MAP must be a JSON object of column names to field IDs.")
    return value


def _api_token() -> str:
    """Read the token from the environment or a local token file."""
    token = os.environ.get("GHL_API_TOKEN", "").strip()
    if token:
        return token
    token_path_value = os.environ.get("GHL_API_TOKEN_FILE", "").strip()
    if not token_path_value:
        return ""
    token_path = Path(token_path_value).expanduser()
    try:
        return token_path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise GoHighLevelConfigError(f"Unable to read GHL_API_TOKEN_FILE: {token_path}") from exc


def _request(method: str, url: str, token: str, location_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    request = Request(url, data=body, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Version": os.environ.get("GHL_API_VERSION", "v3"),
        "Content-Type": "application/json",
        "Accept": "application/json",
    })
    # Location ID is required by the upsert endpoint and is also accepted as
    # a header by current API versions.
    request.add_header("Location-Id", location_id)
    try:
        with urlopen(request, timeout=float(os.environ.get("GHL_TIMEOUT", "30"))) as response:
            raw = response.read().decode("utf-8")
    except (HTTPError, URLError, TimeoutError) as exc:
        detail = exc.read().decode("utf-8", errors="replace") if isinstance(exc, HTTPError) else str(exc)
        raise RuntimeError(f"GoHighLevel API request failed: {detail}") from exc
    try:
        return json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        return {}


def _contact_payload(row: dict[str, str], custom_map: dict[str, str]) -> tuple[dict[str, Any], list[str]]:
    payload: dict[str, Any] = {key: value for column, key in STANDARD_FIELDS.items() if (value := row.get(column, "").strip())}
    if payload.get("country"):
        payload["country"] = COUNTRY_CODES.get(payload["country"], payload["country"].upper() if len(payload["country"]) == 2 else payload["country"])
    for column, key in (("City", "city"), ("State", "state"), ("Postal Code", "postalCode"), ("Address", "address1")):
        if row.get(column, "").strip():
            payload[key] = row[column].strip()
    tags = [tag.strip() for tag in row.get("Tags", "").replace(";", ",").split(",") if tag.strip()]
    if tags:
        payload["tags"] = tags
    custom_fields = [{"id": field_id, "fieldValue": row[column].strip()} for column, field_id in custom_map.items() if row.get(column, "").strip()]
    if custom_fields:
        payload["customFields"] = custom_fields
    unmapped = [column for column, value in row.items() if value.strip() and column not in STANDARD_FIELDS and column not in custom_map and column not in {"City", "State", "Postal Code", "Address", "Tags"}]
    return payload, unmapped


def upload_contacts(rows: list[tuple[int, dict[str, str]]]) -> list[UploadResult]:
    """Upsert each matching sheet row into the configured GHL location."""
    token = _api_token()
    location_id = os.environ.get("GHL_LOCATION_ID", "").strip()
    if not token or not location_id:
        raise GoHighLevelConfigError("Set GHL_API_TOKEN (or GHL_API_TOKEN_FILE) and GHL_LOCATION_ID to enable GoHighLevel upload.")
    base_url = os.environ.get("GHL_API_BASE_URL", "https://services.leadconnectorhq.com").rstrip("/")
    custom_map = _custom_field_map()
    results: list[UploadResult] = []
    for row_number, row in rows:
        payload, unmapped = _contact_payload(row, custom_map)
        if not any(payload.get(field) for field in ("email", "phone", "firstName", "lastName", "companyName")):
            raise ValueError(f"Sheet row {row_number} has no usable contact identity (email, phone, name, or business name).")
        response = _request("POST", f"{base_url}/contacts/upsert", token, location_id, {**payload, "locationId": location_id})
        contact = response.get("contact", response)
        contact_id = contact.get("id") if isinstance(contact, dict) else None
        if _truthy(os.environ.get("GHL_UPLOAD_DETAILS_NOTE"), default=True) and contact_id and unmapped:
            details = "\n".join(f"{column}: {row[column]}" for column in unmapped)
            _request("POST", f"{base_url}/contacts/{contact_id}/notes", token, location_id, {"body": f"YouTube analysis details (sheet row {row_number}):\n{details}"})
        results.append(UploadResult(row_number, contact_id))
    return results
