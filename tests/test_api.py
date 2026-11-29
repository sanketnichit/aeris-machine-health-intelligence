import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from src.api import make_server
from src.telemetry_contract import validate_batch


def batch():
    return {"schema_version":1,"records":[{"asset_id":"bearing-1",
        "timestamp":"2026-11-24T20:00:00+05:30",
        "measurements":{"horizontal_vibration_rms":{"value":1.25,"unit":"m/s2"}}}]}


def test_normalization():
    result=validate_batch(batch())
    assert result["records"][0]["timestamp"]=="2026-11-24T14:30:00Z"
    assert result["validated_records"]==1
    assert result["persisted"] is False and result["forecast"] is None


@pytest.mark.parametrize("value",[True,float("nan"),float("inf"),-1,"1"])
def test_invalid_measurement(value):
    data=batch()
    data["records"][0]["measurements"]["horizontal_vibration_rms"]["value"]=value
    with pytest.raises(ValueError):
        validate_batch(data)


def test_duplicate_timestamp_and_wrong_unit():
    data=batch()
    data["records"].append(data["records"][0].copy())
    with pytest.raises(ValueError,match="strictly increase"):
        validate_batch(data)
    data=batch()
    data["records"][0]["measurements"]["horizontal_vibration_rms"]["unit"]="g"
    with pytest.raises(ValueError,match="contract"):
        validate_batch(data)


@pytest.fixture
def service(tmp_path):
    server=make_server(port=0,database=tmp_path/"telemetry.sqlite3")
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_http_health_evidence_schema(service):
    for route in ("/health","/v1/evidence","/v1/schema"):
        with urlopen(service+route,timeout=5) as response:
            assert response.status==200
            result=json.load(response)
            if route=="/v1/evidence":
                assert len(result["evidence"])>=8


def test_http_validation_and_rejection(service):
    def request(raw):
        return urlopen(Request(service+"/v1/telemetry/validate",data=raw,
            headers={"Content-Type":"application/json"}),timeout=5)
    with request(json.dumps(batch()).encode()) as response:
        assert json.load(response)["status"]=="validated_only"
    for raw in (b'{"schema_version":1,"schema_version":1,"records":[]}',b'{"x":NaN}',b"{}"):
        with pytest.raises(HTTPError) as exc:
            request(raw)
        assert exc.value.code==400


def test_http_persistent_ingestion(service):
    def post(route,payload):
        with urlopen(Request(service+route,data=json.dumps(payload).encode(),
                     headers={"Content-Type":"application/json"}),timeout=5) as response:
            return json.load(response)
    post("/v1/assets",{"asset_id":"bearing-1","name":"Demo","expected_measurements":["horizontal_vibration_rms"]})
    assert post("/v1/telemetry/ingest",batch())["inserted"]==1
    assert post("/v1/telemetry/ingest",batch())["duplicates"]==1
    with urlopen(service+"/v1/telemetry/history?asset_id=bearing-1",timeout=5) as response:
        assert len(json.load(response)["records"])==1
    with urlopen(service+"/v1/assets",timeout=5) as response:
        assert json.load(response)["assets"][0]["quality"]=="complete"
    changed=batch()
    changed["records"][0]["measurements"]["horizontal_vibration_rms"]["value"]=2
    with pytest.raises(HTTPError) as exc:
        post("/v1/telemetry/ingest",changed)
    assert exc.value.code==409


@pytest.mark.parametrize("host", ["0.0.0.0", "", "192.0.2.1", "localhost"])
def test_non_loopback_requires_token(host):
    with pytest.raises(ValueError, match="required"):
        make_server(host=host, port=0)


def test_authenticated_non_loopback_bind():
    with make_server(host="0.0.0.0", port=0, token="a" * 32) as server:
        assert server.token == "a" * 32


def test_evidence_cache_refreshes_on_change_and_expiry(tmp_path, monkeypatch):
    from src import api

    version = tmp_path / "VERSION"
    version.write_text("0.2.0")
    evidence = tmp_path / "manifest.json"
    evidence.write_text("{}")
    calls = []
    clock = [0.0]
    monkeypatch.setattr(api, "ROOT", tmp_path)
    monkeypatch.setattr(api, "VERSION_PATH", version)
    monkeypatch.setattr(api.time, "monotonic", lambda: clock[0])

    def verify(root):
        calls.append(root)
        if evidence.read_text() != "{}":
            raise ValueError("invalid evidence")
        return [{"file": "example.json"}]

    monkeypatch.setattr(api, "verify", verify)
    cache = api.EvidenceCache()
    assert cache.get()["version"] == "0.2.0"
    assert cache.get()["version"] == "0.2.0"
    assert len(calls) == 1
    clock[0] = api.EVIDENCE_CACHE_SECONDS
    cache.get()
    assert len(calls) == 2
    evidence.write_text("broken")
    with pytest.raises(ValueError, match="invalid evidence"):
        cache.get()
    assert len(calls) == 3
    with pytest.raises(ValueError):
        cache.get()


def test_invalid_json_does_not_echo_decoder_details(service):
    request = Request(service + "/v1/telemetry/validate", data=b'{"private":NaN}',
                      headers={"Content-Type": "application/json"})
    with pytest.raises(HTTPError) as exc:
        urlopen(request, timeout=5)
    assert exc.value.code == 400
    assert json.load(exc.value) == {"error": "Invalid request body"}


@pytest.mark.parametrize("token", ["short", "a" * 31, "a" * 32 + " ", "é" * 32, 42])
def test_invalid_api_token(token):
    with pytest.raises(ValueError, match="API token"):
        make_server(port=0, token=token)


def test_token_protects_reads_and_writes(tmp_path):
    token = "a" * 32
    with make_server(port=0, database=tmp_path / "auth.sqlite3", token=token) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}"
        try:
            for route in ("/health", "/v1/schema", "/v1/evidence"):
                with urlopen(url + route, timeout=5) as response:
                    assert response.status == 200

            for headers in ({}, {"Authorization": "Bearer " + "b" * 32}):
                for route, data in (
                    ("/v1/assets", None),
                    ("/v1/telemetry/ingest", json.dumps(batch()).encode()),
                ):
                    request = Request(url + route, data=data, headers=headers)
                    with pytest.raises(HTTPError) as exc:
                        urlopen(request, timeout=5)
                    assert exc.value.code == 401

            headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
            payload = {"asset_id": "bearing-1", "name": "Demo",
                       "expected_measurements": ["horizontal_vibration_rms"]}
            with urlopen(Request(url + "/v1/assets", data=json.dumps(payload).encode(),
                                 headers=headers), timeout=5) as response:
                assert response.status == 200
            with urlopen(Request(url + "/v1/telemetry/ingest",
                                 data=json.dumps(batch()).encode(),
                                 headers=headers), timeout=5) as response:
                assert json.load(response)["inserted"] == 1
            with urlopen(Request(url + "/v1/assets", headers=headers), timeout=5) as response:
                assert json.load(response)["assets"][0]["asset_id"] == "bearing-1"
        finally:
            server.shutdown()
            thread.join(timeout=5)


def test_evidence_endpoint_fails_closed(service, monkeypatch):
    from src import api

    with urlopen(service + "/v1/evidence", timeout=5) as response:
        assert response.status == 200

    def reject(_):
        raise ValueError("unverified")

    monkeypatch.setattr(api, "verify", reject)
    monkeypatch.setattr(api, "EVIDENCE_CACHE_SECONDS", 0)
    # Force refresh of the existing entry, independent of wall-clock timing.
    monkeypatch.setattr(api.EvidenceCache, "fingerprint", lambda self: ("changed",))
    with pytest.raises(HTTPError) as exc:
        urlopen(service + "/v1/evidence", timeout=5)
    assert exc.value.code == 503
    assert json.load(exc.value) == {"error": "Evidence integrity unavailable"}
