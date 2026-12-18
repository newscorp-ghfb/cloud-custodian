# Copyright The Cloud Custodian Authors.
# SPDX-License-Identifier: Apache-2.0
import json
import re
from importlib import metadata
from unittest import mock

import requests
from oauthlib.oauth2 import BackendApplicationClient
from requests_oauthlib import OAuth2Session

TOKEN_URL = "https://auth.example.invalid/token"


def test_oauthlib_version_is_patched():
    # PE-21690: 4.0.1 is the first release fixing CVE-2026-49272 and CVE-2026-118669.
    # Compare only the leading numeric parts so pre-release tags do not raise.
    parts = re.findall(r"\d+", metadata.version("oauthlib"))[:3]
    assert tuple(int(part) for part in parts) >= (4, 0, 1)


def test_requests_oauthlib_client_token_fetch():
    # Smoke test of the client-side token fetch that requests-oauthlib builds on oauthlib.
    response = requests.Response()
    response.status_code = 200
    response.headers["Content-Type"] = "application/json"
    response.request = requests.Request("POST", TOKEN_URL).prepare()
    response._content = json.dumps(
        {"access_token": "test-token", "token_type": "Bearer", "expires_in": 3600}
    ).encode()

    session = OAuth2Session(client=BackendApplicationClient(client_id="test-client"))
    with mock.patch("requests.Session.request", return_value=response) as request:
        token = session.fetch_token(token_url=TOKEN_URL, client_secret="test-only")

    assert request.call_count == 1
    assert token["access_token"] == "test-token"
