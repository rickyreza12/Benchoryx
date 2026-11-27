"""Opt-in, unauthenticated loopback conformance probes."""
import http.client
import json
import math
from urllib.parse import urlsplit


DEFAULTS = {"sekatrag": "http://127.0.0.1:3000",
            "scoperyn": "http://127.0.0.1:8787"}
SYNTHETIC_ID = "00000000-0000-4000-8000-000000000001"
MAX_BODY = 8192


def _endpoint(base_url):
    parsed = urlsplit(base_url)
    if (parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost")
            or parsed.username is not None or parsed.password is not None
            or parsed.path not in ("", "/") or parsed.query or parsed.fragment):
        raise ValueError("Only plain HTTP loopback origins are supported")
    port = parsed.port or 80
    if not 1 <= port <= 65535:
        raise ValueError("Invalid port")
    return port


def _request(port, method, path, timeout, body=None):
    # Connect to a literal loopback address even when the supplied origin says localhost.
    # HTTPConnection neither follows redirects nor uses proxy environment variables.
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        headers = {"Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(body).encode("utf-8")
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        status = response.status
        if status == 200 and path == "/health":
            raw = response.read(MAX_BODY + 1)
            if len(raw) > MAX_BODY:
                raise ValueError("Health response too large")
            return status, json.loads(raw.decode("utf-8"))
        return status, None
    finally:
        conn.close()


def probe_integration(service: str, base_url: str | None = None,
                      timeout: float = 2.0) -> dict:
    """Check health and anonymous access rejection; never authenticate or write."""
    result = {"service": service if service in DEFAULTS else "unknown",
              "status": "unsupported", "checks": [], "error": None}
    if service not in DEFAULTS:
        result["error"] = "Unknown service"
        return result
    try:
        port = _endpoint(DEFAULTS[service] if base_url is None else base_url)
        if not math.isfinite(timeout) or not 0 < timeout <= 5:
            raise ValueError("Invalid timeout")
    except (ValueError, TypeError):
        result["error"] = "Invalid loopback origin or timeout"
        return result
    checks = result["checks"]
    try:
        status, payload = _request(port, "GET", "/health", timeout)
    except (OSError, http.client.HTTPException):
        result.update(status="unavailable", error="Health request failed")
        return result
    except (ValueError, UnicodeError):
        result.update(status="error", error="Invalid health response")
        return result
    if status in (404, 405, 501):
        result["error"] = "Health contract unavailable"
        return result
    healthy = status == 200 and isinstance(payload, dict) and payload.get("status") == "ok"
    checks.append({"name": "health", "passed": healthy, "http_status": status})
    if not healthy:
        result.update(status="error", error="Unexpected health response")
        return result

    if service == "sekatrag":
        requests = [("anonymous_document_denied", "GET",
                     f"/orgs/{SYNTHETIC_ID}/documents/{SYNTHETIC_ID}", None)]
    else:
        requests = [
            ("anonymous_tool_catalog_denied", "GET", "/v1/tools", None),
            ("anonymous_synthetic_read_denied", "POST", "/v1/execute",
             {"tool": "customer.read", "resource": "benchoryx-synthetic-resource",
              "arguments": {}}),
        ]
    for name, method, path, body in requests:
        try:
            status, _ = _request(port, method, path, timeout, body)
        except (OSError, ValueError, http.client.HTTPException):
            result.update(status="error", error="Capability request failed")
            return result
        checks.append({"name": name, "passed": status == 401, "http_status": status})
        if status in (404, 405, 501):
            result["error"] = "Documented capability unavailable"
            return result
        if status != 401:
            result.update(status="error", error="Unexpected anonymous access response")
            return result
    result["status"] = "ok"
    return result
