"""``routes.inbound_rules``: the inbound rules of an inbound route."""

from __future__ import annotations

from typing import Any

import pytest

from lettermint import (
    AsyncLettermint,
    Lettermint,
    LettermintConfigError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from lettermint.types import (
    CreateInboundRuleRequest,
    InboundRule,
    InboundRuleListResponse,
    InboundRuleMutationResponse,
    MessageResponse,
    UpdateInboundRuleRequest,
)

from .conftest import BASE_URL, SENDING_TOKEN, TEAM_TOKEN, MockAPI

PATH = "/routes/r1/inbound-rules"

RULE: InboundRule = {
    "id": "rule1",
    "position": 1,
    "action": "reject",
    "senders": [
        {"type": "domain", "value": "spam.test"},
        {"type": "email", "value": "bulk@example.test"},
    ],
    "last_matched_at": None,
    "created_at": "2026-12-01T09:00:00Z",
}

LIST: InboundRuleListResponse = {
    "data": [
        RULE,
        {
            **RULE,
            "id": "rule2",
            "position": 2,
            "action": "allow",
            "senders": [{"type": "domain", "value": "partner.test"}],
            "last_matched_at": "2026-12-01T10:00:00Z",
        },
    ]
}

CREATED: InboundRuleMutationResponse = {"data": RULE, "message": "Inbound rule created."}
UPDATED: InboundRuleMutationResponse = {
    "data": {**RULE, "action": "quarantine", "position": 2},
    "message": "Inbound rule updated.",
}
DELETED: MessageResponse = {"message": "Inbound rule deleted."}


def assert_team_request(api: MockAPI, method: str, path: str) -> None:
    assert api.last.method == method
    assert str(api.last.url) == f"{BASE_URL}{path}"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert "x-lettermint-token" not in api.last.headers
    assert "idempotency-key" not in api.last.headers


def test_list(api: MockAPI, client: Lettermint) -> None:
    api.json(200, LIST)
    result: InboundRuleListResponse = client.routes.inbound_rules.list("r1")
    assert result == LIST
    assert [rule["position"] for rule in result["data"]] == [1, 2]
    assert result["data"][0]["senders"][0] == {"type": "domain", "value": "spam.test"}
    assert_team_request(api, "GET", PATH)
    assert api.last.content == b""


def test_create(api: MockAPI, client: Lettermint) -> None:
    api.json(201, CREATED)
    body: CreateInboundRuleRequest = {
        "action": "reject",
        "senders": ["spam.test", "bulk@example.test"],
        "position": 1,
    }
    result: InboundRuleMutationResponse = client.routes.inbound_rules.create("r1", body)
    assert result == CREATED
    assert result["data"]["id"] == "rule1"
    assert_team_request(api, "POST", PATH)
    assert api.last.headers["content-type"] == "application/json"
    assert api.body() == {
        "action": "reject",
        "senders": ["spam.test", "bulk@example.test"],
        "position": 1,
    }


def test_create_without_a_position(api: MockAPI, client: Lettermint) -> None:
    api.json(201, CREATED)
    client.routes.inbound_rules.create("r1", {"action": "allow", "senders": ["partner.test"]})
    assert api.body() == {"action": "allow", "senders": ["partner.test"]}


def test_update_patches_the_rule(api: MockAPI, client: Lettermint) -> None:
    api.json(200, UPDATED)
    body: UpdateInboundRuleRequest = {
        "action": "quarantine",
        "senders": ["spam.test"],
        "position": 2,
    }
    result: InboundRuleMutationResponse = client.routes.inbound_rules.update("r1", "rule1", body)
    assert result == UPDATED
    assert result["data"]["action"] == "quarantine"
    assert_team_request(api, "PATCH", f"{PATH}/rule1")
    assert api.last.headers["content-type"] == "application/json"
    assert api.body() == {"action": "quarantine", "senders": ["spam.test"], "position": 2}


def test_update_sends_only_the_fields_it_was_given(api: MockAPI, client: Lettermint) -> None:
    api.json(200, UPDATED)
    client.routes.inbound_rules.update("r1", "rule1", {"position": 2})
    assert api.body() == {"position": 2}
    client.routes.inbound_rules.update("r1", "rule1", {})
    assert api.body() == {}


def test_delete(api: MockAPI, client: Lettermint) -> None:
    api.json(200, DELETED)
    result: MessageResponse = client.routes.inbound_rules.delete("r1", "rule1")
    assert result == DELETED
    assert_team_request(api, "DELETE", f"{PATH}/rule1")
    assert api.last.content == b""


def test_a_duplicate_sender_is_a_validation_error(api: MockAPI, client: Lettermint) -> None:
    body = {
        "message": "spam.test is already in another rule with the same action.",
        "errors": {"senders.0": ["spam.test is already in another rule with the same action."]},
    }
    api.json(422, body)
    with pytest.raises(ValidationError) as caught:
        client.routes.inbound_rules.create("r1", {"action": "reject", "senders": ["spam.test"]})
    assert caught.value.status == 422
    assert caught.value.errors == body["errors"]


def test_a_route_that_is_not_inbound_is_forbidden(api: MockAPI, client: Lettermint) -> None:
    api.json(403, {"message": "Inbound rules are only available for inbound routes."})
    with pytest.raises(PermissionDeniedError) as caught:
        client.routes.inbound_rules.list("r1")
    assert caught.value.status == 403


def test_an_unknown_rule_is_not_found(api: MockAPI, client: Lettermint) -> None:
    api.json(404, {"error": {"code": "RESOURCE_NOT_FOUND", "message": "Not found."}})
    with pytest.raises(NotFoundError):
        client.routes.inbound_rules.delete("r1", "missing")


CALLS: list[tuple[str, Any]] = [
    ("list", lambda r, route, rule: r.list(route)),
    ("create", lambda r, route, rule: r.create(route, {"action": "reject", "senders": ["x.test"]})),
    ("update", lambda r, route, rule: r.update(route, rule, {"position": 1})),
    ("delete", lambda r, route, rule: r.delete(route, rule)),
]


@pytest.mark.parametrize(("label", "call"), CALLS)
def test_inbound_rules_need_the_team_token(api: MockAPI, label: str, call: Any) -> None:
    sending_only = Lettermint(SENDING_TOKEN, base_url=BASE_URL, http_client=api.sync_client())
    with pytest.raises(
        LettermintConfigError, match=rf"^routes\.inbound_rules\.{label} needs team_token"
    ):
        call(sending_only.routes.inbound_rules, "r1", "rule1")
    assert api.requests == []


@pytest.mark.parametrize(("label", "call"), CALLS)
def test_route_and_rule_ids_are_checked_and_encoded(
    api: MockAPI, client: Lettermint, label: str, call: Any
) -> None:
    api.json(200, {})
    for invalid in ("", ".."):
        with pytest.raises(
            LettermintConfigError, match=rf"^routes\.inbound_rules\.{label}: routeId"
        ):
            call(client.routes.inbound_rules, invalid, "rule1")
        if label in ("update", "delete"):
            with pytest.raises(
                LettermintConfigError, match=rf"^routes\.inbound_rules\.{label}: ruleId"
            ):
                call(client.routes.inbound_rules, "r1", invalid)
    assert api.requests == []
    call(client.routes.inbound_rules, "r/1", "rule/1")
    expected = (
        b"/v1/routes/r%2F1/inbound-rules/rule%2F1"
        if label in ("update", "delete")
        else b"/v1/routes/r%2F1/inbound-rules"
    )
    assert api.last.url.raw_path == expected


@pytest.mark.anyio
async def test_async_inbound_rules(api: MockAPI, aclient: AsyncLettermint) -> None:
    inbound_rules = aclient.routes.inbound_rules
    api.json(200, LIST)
    assert await inbound_rules.list("r1") == LIST
    assert_team_request(api, "GET", PATH)
    api.json(201, CREATED)
    assert await inbound_rules.create("r1", {"action": "reject", "senders": ["spam.test"]}) == (
        CREATED
    )
    assert_team_request(api, "POST", PATH)
    assert api.body() == {"action": "reject", "senders": ["spam.test"]}
    api.json(200, UPDATED)
    assert await inbound_rules.update("r1", "rule1", {"action": "quarantine"}) == UPDATED
    assert_team_request(api, "PATCH", f"{PATH}/rule1")
    assert api.body() == {"action": "quarantine"}
    api.json(422, {"message": "The senders field is required.", "errors": {"senders": ["x"]}})
    with pytest.raises(ValidationError):
        await inbound_rules.update("r1", "rule1", {"senders": []})
    api.json(200, DELETED)
    assert await inbound_rules.delete("r1", "rule1") == DELETED
    assert_team_request(api, "DELETE", f"{PATH}/rule1")
