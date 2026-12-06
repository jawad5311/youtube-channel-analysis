"""GoHighLevel contact upsert for rows exported from the lead sheet."""
from __future__ import annotations

import json
from datetime import datetime, timezone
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
COUNTRY_CODES_PATH = Path("config/gohighlevel-country-codes.json")


def _load_country_codes() -> dict[str, str]:
    """Load the official GoHighLevel ISO alpha-2 country list."""
    try:
        document = json.loads(COUNTRY_CODES_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GoHighLevelConfigError(
            f"GoHighLevel country-code list must be readable JSON: {COUNTRY_CODES_PATH}"
        ) from exc
    if not isinstance(document, dict):
        raise GoHighLevelConfigError("GoHighLevel country-code list must be a JSON object.")
    return {str(name).strip().casefold(): str(code).strip().upper() for code, name in document.items()}


COUNTRY_CODES = _load_country_codes()
COUNTRY_CODES.update({"uk": "GB", "usa": "US", "united states of america": "US", "south korea": "KR"})


def _truthy(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _field_map() -> tuple[dict[str, str], dict[str, str]]:
    map_path = Path(os.environ.get("GHL_FIELD_MAP_FILE", "config/gohighlevel-field-map.json")).expanduser()
    if map_path.exists():
        try:
            document = json.loads(map_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise GoHighLevelConfigError(f"GHL field map must be readable JSON: {map_path}") from exc
        if not isinstance(document, dict):
            raise GoHighLevelConfigError("GHL field map must be a JSON object.")
        standard = document.get("standard_fields", {})
        custom = document.get("custom_fields", {})
        if not isinstance(standard, dict) or not isinstance(custom, dict):
            raise GoHighLevelConfigError("GHL field map must contain standard_fields and custom_fields objects.")
        custom_ids = {}
        for column, definition in custom.items():
            if isinstance(definition, dict):
                field_id = definition.get("id")
            else:
                field_id = definition
            if not isinstance(column, str) or not isinstance(field_id, str) or not field_id.strip():
                raise GoHighLevelConfigError(f"Invalid custom field mapping for {column!r}.")
            custom_ids[column] = field_id
        return {str(k): str(v) for k, v in standard.items()}, custom_ids

    raw = os.environ.get("GHL_CUSTOM_FIELD_MAP", "{}").strip()
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise GoHighLevelConfigError("GHL_CUSTOM_FIELD_MAP must be valid JSON.") from exc
    if not isinstance(value, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in value.items()):
        raise GoHighLevelConfigError("GHL_CUSTOM_FIELD_MAP must be a JSON object of column names to field IDs.")
    return {}, value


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
        "User-Agent": os.environ.get("GHL_USER_AGENT", "Mozilla/5.0"),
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


def _contact_payload(row: dict[str, str], custom_map: dict[str, str], standard_map: dict[str, str] | None = None) -> tuple[dict[str, Any], list[str]]:
    standard_map = standard_map or STANDARD_FIELDS
    payload: dict[str, Any] = {key: value for column, key in standard_map.items() if (value := row.get(column, "").strip())}
    if payload.get("country"):
        country = payload["country"].strip()
        payload["country"] = COUNTRY_CODES.get(country.casefold(), country.upper() if len(country) == 2 else country)
    for column, key in (("City", "city"), ("State", "state"), ("Postal Code", "postalCode"), ("Address", "address1")):
        if row.get(column, "").strip():
            payload[key] = row[column].strip()
    tags = [tag.strip() for tag in row.get("Tags", "").replace(";", ",").split(",") if tag.strip()]
    if tags:
        payload["tags"] = tags
    custom_fields = []
    for column, field_id in custom_map.items():
        value = row.get(column, "").strip()
        if not value:
            continue
        if column == "Analysis Date":
            try:
                value = datetime.strptime(value, "%d %b, %y - %H:%M").replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")
            except ValueError:
                pass
        custom_fields.append({"id": field_id, "fieldValue": value})
    if custom_fields:
        payload["customFields"] = custom_fields
    mapped_columns = set(standard_map) | set(custom_map)
    unmapped = [column for column, value in row.items() if value.strip() and column not in mapped_columns and column not in {"City", "State", "Postal Code", "Address", "Tags", "GHL Contact ID"}]
    return payload, unmapped


def upload_contacts(rows: list[tuple[int, dict[str, str]]]) -> list[UploadResult]:
    """Upsert each matching sheet row into the configured GHL location."""
    token = _api_token()
    location_id = os.environ.get("GHL_LOCATION_ID", "").strip()
    if not token or not location_id:
        raise GoHighLevelConfigError("Set GHL_API_TOKEN (or GHL_API_TOKEN_FILE) and GHL_LOCATION_ID to enable GoHighLevel upload.")
    base_url = os.environ.get("GHL_API_BASE_URL", "https://services.leadconnectorhq.com").rstrip("/")
    file_standard_map, custom_map = _field_map()
    standard_map = file_standard_map or STANDARD_FIELDS
    results: list[UploadResult] = []
    for row_number, row in rows:
        payload, unmapped = _contact_payload(row, custom_map, standard_map)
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


