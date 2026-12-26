"""HTTP-тесты REST API."""

import json

import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture
def client(tmp_path):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"stock": {"A": 5}}), encoding="utf-8")
    with TestClient(create_app(config)) as test_client:
        yield test_client


def reserve(client, reservation_id="r1", sku="A", quantity=5):
    body = {"id": reservation_id, "sku": sku, "quantity": quantity}
    return client.post("/reservations", json=body)


def state(client):
    response = client.get("/state")
    assert response.status_code == 200
    return response.json()


def assert_error(response, status, code):
    assert response.status_code == status
    assert response.json() == {"detail": code}


def test_initial_state(client):
    assert state(client) == {"available": {"A": 5}, "active_ids": []}


def test_app_config_variable(tmp_path, monkeypatch):
    config = tmp_path / "other.json"
    config.write_text(json.dumps({"stock": {"B": 2}}), encoding="utf-8")
    monkeypatch.setenv("APP_CONFIG", str(config))

    with TestClient(create_app()) as client:
        assert state(client) == {"available": {"B": 2}, "active_ids": []}


def test_reserve_and_cancel(client):
    response = reserve(client)
    assert response.status_code == 201
    assert response.json() == {"id": "r1"}
    assert state(client) == {"available": {"A": 0}, "active_ids": ["r1"]}

    response = client.delete("/reservations/r1")
    assert response.status_code == 204
    assert response.content == b""
    assert state(client) == {"available": {"A": 5}, "active_ids": []}


@pytest.mark.parametrize(
    ("reservation_id", "sku", "quantity", "status", "code"),
    [
        ("r1", "X", 0, 409, "duplicate_id"),
        ("r2", "X", 0, 404, "unknown_sku"),
        ("r2", "A", 0, 422, "invalid_quantity"),
        ("r2", "A", 5, 409, "insufficient_stock"),
    ],
)
def test_reservation_errors(client, reservation_id, sku, quantity, status, code):
    assert reserve(client, quantity=1).status_code == 201
    before = state(client)

    assert_error(reserve(client, reservation_id, sku, quantity), status, code)
    assert state(client) == before


def test_cancel_not_active(client):
    before = state(client)
    assert_error(client.delete("/reservations/r1"), 404, "not_active")
    assert state(client) == before


def test_id_rules(client):
    # Отклонённый запрос не занимает ID.
    assert_error(reserve(client, quantity=6), 409, "insufficient_stock")
    assert reserve(client).status_code == 201

    # Успешный ID занят и после отмены.
    assert client.delete("/reservations/r1").status_code == 204
    assert_error(reserve(client), 409, "duplicate_id")


@pytest.mark.parametrize("missing", ["id", "sku", "quantity"])
def test_missing_field(client, missing):
    body = {"id": "r1", "sku": "A", "quantity": 1}
    del body[missing]

    response = client.post("/reservations", json=body)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    assert state(client) == {"available": {"A": 5}, "active_ids": []}


@pytest.mark.parametrize(
    "body",
    [
        {"id": "", "sku": "A", "quantity": 1},
        {"id": "a b", "sku": "A", "quantity": 1},
        {"id": "r1", "sku": "A", "quantity": "1"},
        {"id": "r1", "sku": "A", "quantity": 1.5},
    ],
)
def test_invalid_types(client, body):
    assert client.post("/reservations", json=body).status_code == 422


def test_broken_json(client):
    response = client.post(
        "/reservations",
        content='{"id":',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_control_scenario(client):
    assert reserve(client, "r1", "A", 5).status_code == 201

    before = state(client)
    assert_error(reserve(client, "r2", "A", 1), 409, "insufficient_stock")
    assert state(client) == before

    assert client.delete("/reservations/r1").status_code == 204
    assert reserve(client, "r2", "A", 1).status_code == 201
    assert state(client) == {"available": {"A": 4}, "active_ids": ["r2"]}
