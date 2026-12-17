"""A client for the practice API, using only Python's standard library (Appendix E).

call() returns the status and the JSON body for any answer, success or error. If no
answer comes at all (the server is down, or the timeout passes), urlopen raises
URLError or TimeoutError, and the caller decides what to do (Chapter 11).
"""

import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from practice_api import KEY


def call(
    base_url: str, method: str, path: str, body: object = None, key: str | None = KEY
) -> tuple[int, dict]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if key is not None:
        headers["Authorization"] = f"Bearer {key}"
    request = Request(base_url + path, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=5.0) as response:
            return response.status, json.loads(response.read())
    except HTTPError as error:  # the server answered, with an error status
        return error.code, json.loads(error.read())
