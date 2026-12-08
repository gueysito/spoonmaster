"""Bounded HTTPS JSON for fixed hosts. Redirects are refused and errors carry no body."""

import json
import urllib.error
import urllib.request
from urllib.parse import urlsplit

ALLOWED_HOSTS = frozenset({"webservice.recruit.co.jp", "places.googleapis.com"})


class UpstreamError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def open_https(request, timeout):
    return urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout)


def request_json(url, *, method="GET", payload=None, headers=None, limit=200_000, timeout=12):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in ALLOWED_HOSTS or parts.username:
        raise UpstreamError("unexpected_host")
    hdrs = {"User-Agent": "Spoonmaster", "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        response = open_https(request, timeout)
    except UpstreamError:
        raise
    except urllib.error.HTTPError as error:
        error.close()
        raise UpstreamError("upstream_status") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise UpstreamError("upstream_unreachable") from None
    try:
        if getattr(response, "status", 200) != 200:
            raise UpstreamError("upstream_status")
        raw = response.read(limit + 1)
    finally:
        response.close()
    if len(raw) > limit:
        raise UpstreamError("response_too_large")
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        raise UpstreamError("invalid_response") from None
    if not isinstance(parsed, dict):
        raise UpstreamError("invalid_response")
    return parsed
