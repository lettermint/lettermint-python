"""``routes``: the inbound settings of a route reach the wire and come back in the response."""

from __future__ import annotations

import pytest

from lettermint import AsyncLettermint, Lettermint
from lettermint.types import (
    RouteData,
    RouteMutationResponse,
    StoreRouteData,
    UpdateRouteData,
)

from .conftest import BASE_URL, TEAM_TOKEN, MockAPI

ROUTE: RouteData = {
    "id": "r1",
    "project_id": "p1",
    "slug": "inbound",
    "name": "Inbound",
    "route_type": "inbound",
    "is_default": False,
    "inbound_spam_threshold": 5.0,
    "inbound_unmatched_action": "quarantine",
    "inbound_quarantine_malware": False,
    "attachment_delivery": "inline",
    "created_at": "2026-12-01T09:00:00Z",
    "updated_at": "2026-12-01T09:00:00Z",
}

SAVED: RouteMutationResponse = {"data": ROUTE, "message": "Route saved."}


def assert_team_request(api: MockAPI, method: str, path: str) -> None:
    assert api.last.method == method
    assert str(api.last.url) == f"{BASE_URL}{path}"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert api.last.headers["content-type"] == "application/json"


def test_create_sends_the_malware_quarantine_and_the_unmatched_action(
    api: MockAPI, client: Lettermint
) -> None:
    api.json(201, SAVED)
    body: StoreRouteData = {
        "name": "Inbound",
        "route_type": "inbound",
        "inbound_quarantine_malware": False,
        "inbound_unmatched_action": "quarantine",
    }
    result: RouteMutationResponse = client.routes.create("p1", body)
    assert result == SAVED
    assert result["data"].get("inbound_unmatched_action") == "quarantine"
    assert result["data"].get("inbound_quarantine_malware") is False
    assert_team_request(api, "POST", "/projects/p1/routes")
    assert api.body() == {
        "name": "Inbound",
        "route_type": "inbound",
        "inbound_quarantine_malware": False,
        "inbound_unmatched_action": "quarantine",
    }


def test_create_leaves_out_the_settings_it_was_not_given(api: MockAPI, client: Lettermint) -> None:
    api.json(201, SAVED)
    client.routes.create("p1", {"name": "Inbound", "route_type": "inbound"})
    assert api.body() == {"name": "Inbound", "route_type": "inbound"}


def test_update_sends_the_malware_quarantine_and_the_unmatched_action(
    api: MockAPI, client: Lettermint
) -> None:
    api.json(200, SAVED)
    body: UpdateRouteData = {
        "inbound_quarantine_malware": True,
        "inbound_unmatched_action": "reject",
    }
    assert client.routes.update("r1", body) == SAVED
    assert_team_request(api, "PUT", "/routes/r1")
    assert api.body() == {"inbound_quarantine_malware": True, "inbound_unmatched_action": "reject"}


def test_update_sends_them_in_the_inbound_settings(api: MockAPI, client: Lettermint) -> None:
    api.json(200, SAVED)
    client.routes.update(
        "r1",
        {
            "inbound_settings": {
                "inbound_spam_threshold": 5.0,
                "inbound_unmatched_action": "spam_filter",
                "inbound_quarantine_malware": False,
            }
        },
    )
    assert api.body() == {
        "inbound_settings": {
            "inbound_spam_threshold": 5.0,
            "inbound_unmatched_action": "spam_filter",
            "inbound_quarantine_malware": False,
        }
    }


def test_update_can_reset_them_with_none(api: MockAPI, client: Lettermint) -> None:
    api.json(200, SAVED)
    client.routes.update(
        "r1", {"inbound_quarantine_malware": None, "inbound_unmatched_action": None}
    )
    assert api.body() == {"inbound_quarantine_malware": None, "inbound_unmatched_action": None}


def test_retrieve_returns_the_settings_and_works_without_them(
    api: MockAPI, client: Lettermint
) -> None:
    api.json(200, ROUTE)
    route: RouteData = client.routes.retrieve("r1")
    assert route.get("inbound_unmatched_action") == "quarantine"
    assert route.get("inbound_quarantine_malware") is False
    transactional = {
        key: value
        for key, value in ROUTE.items()
        if key not in ("inbound_unmatched_action", "inbound_quarantine_malware")
    }
    api.json(200, transactional)
    route = client.routes.retrieve("r1")
    assert "inbound_unmatched_action" not in route
    assert "inbound_quarantine_malware" not in route


@pytest.mark.anyio
async def test_async_create_and_update_send_the_settings(
    api: MockAPI, aclient: AsyncLettermint
) -> None:
    api.json(201, SAVED)
    created = await aclient.routes.create(
        "p1",
        {"name": "Inbound", "route_type": "inbound", "inbound_unmatched_action": "reject"},
    )
    assert created == SAVED
    assert_team_request(api, "POST", "/projects/p1/routes")
    assert api.body()["inbound_unmatched_action"] == "reject"
    api.json(200, SAVED)
    await aclient.routes.update("r1", {"inbound_settings": {"inbound_quarantine_malware": False}})
    assert_team_request(api, "PUT", "/routes/r1")
    assert api.body() == {"inbound_settings": {"inbound_quarantine_malware": False}}
