"""``domains``: the managed DKIM upgrade, DKIM key rotation, reactivation and the DKIM selector
prefix."""

from __future__ import annotations

import inspect
from typing import Any

import pytest

from lettermint import (
    AsyncLettermint,
    ConflictError,
    Lettermint,
    LettermintConfigError,
    NotFoundError,
    ValidationError,
)
from lettermint.types import (
    DomainData,
    DomainDkimTransition,
    DomainListData,
    DomainMutationResponse,
    StoreDomainData,
)

from .conftest import BASE_URL, SENDING_TOKEN, TEAM_TOKEN, MockAPI

TRANSITION: DomainDkimTransition = {
    "type": "legacy_upgrade",
    "state": "awaiting_dns",
    "completes_after": None,
}

UPGRADING: DomainMutationResponse = {
    "data": {
        "id": "d1",
        "domain": "acme.test",
        "dkim_mode": "legacy_txt",
        "rotation_ready": False,
        "dkim_transition": TRANSITION,
        "status_changed_at": None,
        "dns_records": [
            {
                "id": "r1",
                "type": "CNAME",
                "hostname": "lm1._domainkey",
                "fqdn": "lm1._domainkey.acme.test",
                "content": "lm1.acme-test.dkim.lettermint.test",
                "status": "pending",
                "purpose": "dkim",
                "verification_scope": "migration",
                "required_for_verification": False,
                "verified_at": None,
                "last_checked_at": None,
            }
        ],
        "created_at": "2026-11-01T09:00:00Z",
    },
    "message": "DKIM upgrade started.",
}

# (method, HTTP method, path, status, dkim_transition in the response)
CALLS: list[tuple[str, str, str, int, DomainDkimTransition | None]] = [
    ("start_dkim_upgrade", "POST", "/domains/d1/dkim/upgrade", 202, TRANSITION),
    ("cancel_dkim_upgrade", "DELETE", "/domains/d1/dkim/upgrade", 200, None),
    (
        "activate_dkim_upgrade",
        "POST",
        "/domains/d1/dkim/upgrade/activate",
        200,
        {
            "type": "legacy_upgrade",
            "state": "grace_period",
            "completes_after": "2026-11-03T09:00:00Z",
        },
    ),
    (
        "rotate_dkim_key",
        "POST",
        "/domains/d1/dkim/rotate",
        202,
        {"type": "rotation", "state": "preparing", "completes_after": None},
    ),
]


def response_with(transition: DomainDkimTransition | None) -> DomainMutationResponse:
    return {"data": {**UPGRADING["data"], "dkim_transition": transition}, "message": "OK."}


def assert_team_request(api: MockAPI, method: str, path: str) -> None:
    assert api.last.method == method
    assert str(api.last.url) == f"{BASE_URL}{path}"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert "x-lettermint-token" not in api.last.headers
    assert "idempotency-key" not in api.last.headers


@pytest.mark.parametrize(("name", "method", "path", "status", "transition"), CALLS)
def test_dkim_methods(
    api: MockAPI,
    client: Lettermint,
    name: str,
    method: str,
    path: str,
    status: int,
    transition: DomainDkimTransition | None,
) -> None:
    api.json(status, response_with(transition))
    result: DomainMutationResponse = getattr(client.domains, name)("d1")
    assert result == response_with(transition)
    assert result["data"].get("dkim_transition") == transition
    assert_team_request(api, method, path)
    assert api.last.content == b""
    assert "content-type" not in api.last.headers


def test_start_dkim_upgrade_returns_the_new_records(api: MockAPI, client: Lettermint) -> None:
    api.json(202, UPGRADING)
    result = client.domains.start_dkim_upgrade("d1")
    assert result == UPGRADING
    records = result["data"].get("dns_records", [])
    assert [r["verification_scope"] for r in records] == ["migration"]


def test_a_domain_that_already_uses_managed_dkim(api: MockAPI, client: Lettermint) -> None:
    managed: DomainMutationResponse = {
        "data": {**UPGRADING["data"], "dkim_mode": "managed_cname", "dkim_transition": None},
        "message": "The domain already uses managed DKIM.",
    }
    api.json(200, managed)
    assert client.domains.start_dkim_upgrade("d1") == managed


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("start_dkim_upgrade", "DKIM_UPGRADE_UNAVAILABLE"),
        ("cancel_dkim_upgrade", "DKIM_UPGRADE_IN_GRACE_PERIOD"),
        ("activate_dkim_upgrade", "DKIM_UPGRADE_NOT_READY"),
        ("rotate_dkim_key", "DKIM_ROTATION_UNAVAILABLE"),
    ],
)
def test_a_domain_in_the_wrong_state_is_a_validation_error(
    api: MockAPI, client: Lettermint, name: str, code: str
) -> None:
    api.json(422, {"error": {"code": code, "message": "Not possible for this domain."}})
    with pytest.raises(ValidationError) as caught:
        getattr(client.domains, name)("d1")
    assert caught.value.status == 422
    assert caught.value.code == code


def test_an_unknown_domain_is_not_found(api: MockAPI, client: Lettermint) -> None:
    api.json(404, {"error": {"code": "RESOURCE_NOT_FOUND", "message": "Not found."}})
    with pytest.raises(NotFoundError) as caught:
        client.domains.rotate_dkim_key("missing")
    assert caught.value.status == 404


@pytest.mark.parametrize("name", [call[0] for call in CALLS])
def test_dkim_methods_need_the_team_token(api: MockAPI, name: str) -> None:
    sending_only = Lettermint(SENDING_TOKEN, base_url=BASE_URL, http_client=api.sync_client())
    with pytest.raises(LettermintConfigError, match=rf"^domains\.{name} needs team_token"):
        getattr(sending_only.domains, name)("d1")
    assert api.requests == []


@pytest.mark.parametrize("name", [call[0] for call in CALLS])
def test_domain_ids_are_checked_and_encoded(api: MockAPI, client: Lettermint, name: str) -> None:
    api.json(200, UPGRADING)
    method: Any = getattr(client.domains, name)
    for invalid in ("", ".."):
        with pytest.raises(LettermintConfigError, match=rf"^domains\.{name}: domainId"):
            method(invalid)
    assert api.requests == []
    method("d/1")
    assert api.last.url.raw_path.startswith(b"/v1/domains/d%2F1/dkim/")


@pytest.mark.anyio
@pytest.mark.parametrize(("name", "method", "path", "status", "transition"), CALLS)
async def test_async_dkim_methods(
    api: MockAPI,
    aclient: AsyncLettermint,
    name: str,
    method: str,
    path: str,
    status: int,
    transition: DomainDkimTransition | None,
) -> None:
    api.json(status, response_with(transition))
    assert await getattr(aclient.domains, name)("d1") == response_with(transition)
    assert_team_request(api, method, path)
    assert api.last.content == b""


REACTIVATED: DomainMutationResponse = {
    "data": {
        "id": "d1",
        "domain": "acme.test",
        "dkim_mode": "managed_cname",
        "dkim_selector_prefix": "acme",
        "rotation_ready": False,
        "dkim_transition": None,
        "status_changed_at": "2026-12-19T09:00:00Z",
        "deactivated_at": None,
        "dns_records": [
            {
                "id": "r2",
                "type": "CNAME",
                "hostname": "acme1._domainkey",
                "fqdn": "acme1._domainkey.acme.test",
                "content": "acme1.acme-test.dkim.lettermint.test",
                "status": "pending",
                "purpose": "dkim",
                "verification_scope": "current",
                "required_for_verification": True,
                "verified_at": None,
                "last_checked_at": None,
            }
        ],
        "created_at": "2026-10-01T09:00:00Z",
    },
    "message": "Domain reactivated.",
}


def test_reactivate_posts_without_a_body_with_the_team_token(
    api: MockAPI, client: Lettermint
) -> None:
    api.json(200, REACTIVATED)
    result: DomainMutationResponse = client.domains.reactivate("d1")
    assert result == REACTIVATED
    assert result["data"].get("deactivated_at") is None
    assert [r["fqdn"] for r in result["data"].get("dns_records", [])] == [
        "acme1._domainkey.acme.test"
    ]
    assert_team_request(api, "POST", "/domains/d1/reactivate")
    assert api.last.content == b""
    assert "content-type" not in api.last.headers


def test_reactivate_takes_no_body_or_idempotency_key() -> None:
    for cls in (Lettermint, AsyncLettermint):
        client = cls(team_token=TEAM_TOKEN)
        parameters = inspect.signature(client.domains.reactivate).parameters
        assert list(parameters) == ["domain_id", "timeout"]


def test_reactivating_an_active_domain_returns_it_unchanged(
    api: MockAPI, client: Lettermint
) -> None:
    active: DomainMutationResponse = {
        "data": {**REACTIVATED["data"], "status_changed_at": None},
        "message": "The domain is active.",
    }
    api.json(200, active)
    assert client.domains.reactivate("d1") == active


def test_a_domain_that_cannot_be_reactivated_is_a_validation_error(
    api: MockAPI, client: Lettermint
) -> None:
    api.json(
        422,
        {
            "error": {
                "code": "DOMAIN_REACTIVATION_UNAVAILABLE",
                "message": "The domain cannot be reactivated.",
            }
        },
    )
    with pytest.raises(ValidationError) as caught:
        client.domains.reactivate("d1")
    assert caught.value.status == 422
    assert caught.value.code == "DOMAIN_REACTIVATION_UNAVAILABLE"


def test_reactivating_an_unknown_domain_is_not_found(api: MockAPI, client: Lettermint) -> None:
    api.json(404, {"error": {"code": "RESOURCE_NOT_FOUND", "message": "Not found."}})
    with pytest.raises(NotFoundError) as caught:
        client.domains.reactivate("missing")
    assert caught.value.status == 404
    assert caught.value.code == "RESOURCE_NOT_FOUND"


def test_reactivate_needs_the_team_token(api: MockAPI) -> None:
    sending_only = Lettermint(SENDING_TOKEN, base_url=BASE_URL, http_client=api.sync_client())
    with pytest.raises(LettermintConfigError, match=r"^domains\.reactivate needs team_token"):
        sending_only.domains.reactivate("d1")
    assert api.requests == []


def test_reactivate_checks_and_encodes_the_domain_id(api: MockAPI, client: Lettermint) -> None:
    api.json(200, REACTIVATED)
    for invalid in ("", ".."):
        with pytest.raises(LettermintConfigError, match=r"^domains\.reactivate: domainId"):
            client.domains.reactivate(invalid)
    assert api.requests == []
    client.domains.reactivate("d/1")
    assert api.last.url.raw_path == b"/v1/domains/d%2F1/reactivate"


@pytest.mark.anyio
async def test_async_reactivate(api: MockAPI, aclient: AsyncLettermint) -> None:
    api.json(200, REACTIVATED)
    result: DomainMutationResponse = await aclient.domains.reactivate("d1")
    assert result == REACTIVATED
    assert_team_request(api, "POST", "/domains/d1/reactivate")
    assert api.last.content == b""
    assert "content-type" not in api.last.headers


@pytest.mark.anyio
async def test_async_reactivate_errors(api: MockAPI, aclient: AsyncLettermint) -> None:
    api.json(422, {"error": {"code": "DOMAIN_REACTIVATION_UNAVAILABLE", "message": "No."}})
    with pytest.raises(ValidationError) as caught:
        await aclient.domains.reactivate("d1")
    assert caught.value.code == "DOMAIN_REACTIVATION_UNAVAILABLE"


def test_inactive_domains_carry_deactivated_at(api: MockAPI, client: Lettermint) -> None:
    inactive: DomainData = {**REACTIVATED["data"], "deactivated_at": "2026-12-01T00:00:00Z"}
    api.json(200, inactive)
    assert client.domains.retrieve("d1").get("deactivated_at") == "2026-12-01T00:00:00Z"
    listed: DomainListData = {
        "id": "d1",
        "domain": "acme.test",
        "status": "failed_verification",
        "dkim_mode": "managed_cname",
        "status_changed_at": None,
        "deactivated_at": "2026-12-01T00:00:00Z",
        "created_at": "2026-10-01T09:00:00Z",
    }
    api.json(200, {"data": [listed], "next_cursor": None})
    assert [d.get("deactivated_at") for d in client.domains.iterate()] == ["2026-12-01T00:00:00Z"]


def test_an_inactive_domain_cannot_be_verified(api: MockAPI, client: Lettermint) -> None:
    api.json(409, {"error": {"code": "DOMAIN_INACTIVE", "message": "Reactivate it first."}})
    with pytest.raises(ConflictError) as caught:
        client.domains.verify_dns_records("d1")
    assert caught.value.code == "DOMAIN_INACTIVE"


@pytest.mark.parametrize(
    ("body", "sent"),
    [
        ({"domain": "acme.test"}, {"domain": "acme.test"}),
        (
            {"domain": "acme.test", "dkim_selector_prefix": "acme"},
            {"domain": "acme.test", "dkim_selector_prefix": "acme"},
        ),
        (
            {"domain": "acme.test", "dkim_selector_prefix": None},
            {"domain": "acme.test", "dkim_selector_prefix": None},
        ),
    ],
)
def test_create_sends_the_dkim_selector_prefix(
    api: MockAPI, client: Lettermint, body: StoreDomainData, sent: dict[str, Any]
) -> None:
    api.json(201, REACTIVATED["data"])
    created = client.domains.create(body)
    assert created.get("dkim_selector_prefix") == "acme"
    assert api.last.method == "POST"
    assert str(api.last.url) == f"{BASE_URL}/domains"
    assert api.body() == sent
