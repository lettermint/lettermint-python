"""``webhooks.deliveries.retry`` and the delivery fields: the request, the token and the errors.
Also the webhook scopes that exclude projects or routes, and the sample events of ``webhooks.test``."""

from __future__ import annotations

import inspect
from typing import Any

import pytest

from lettermint import (
    APIError,
    AsyncLettermint,
    ConflictError,
    Lettermint,
    LettermintConfigError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ValidationError,
)
from lettermint import types as lm_types
from lettermint.types import (
    RetryWebhookDeliveryResponse,
    StoreWebhookData,
    UpdateWebhookData,
    WebhookDeliveryData,
)

from .conftest import BASE_URL, SENDING_TOKEN, TEAM_TOKEN, MockAPI

QUEUED = {"message": "Webhook delivery retry queued.", "delivery_id": "dl1"}


def test_retry_posts_without_a_body_with_the_team_token(api: MockAPI, client: Lettermint) -> None:
    api.json(202, QUEUED)
    result: RetryWebhookDeliveryResponse = client.webhooks.deliveries.retry("w1", "dl1")
    assert result == QUEUED
    assert api.last.method == "POST"
    assert str(api.last.url) == f"{BASE_URL}/webhooks/w1/deliveries/dl1/retry"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert "x-lettermint-token" not in api.last.headers
    assert api.last.content == b""
    assert "content-type" not in api.last.headers
    assert "idempotency-key" not in api.last.headers


def test_retry_takes_no_idempotency_key() -> None:
    for cls in (Lettermint, AsyncLettermint):
        client = cls(team_token=TEAM_TOKEN)
        parameters = inspect.signature(client.webhooks.deliveries.retry).parameters
        assert list(parameters) == ["webhook_id", "delivery_id", "timeout"]


def test_retry_needs_the_team_token(api: MockAPI) -> None:
    sending_only = Lettermint(SENDING_TOKEN, base_url=BASE_URL, http_client=api.sync_client())
    with pytest.raises(
        LettermintConfigError, match=r"^webhooks\.deliveries\.retry needs team_token"
    ):
        sending_only.webhooks.deliveries.retry("w1", "dl1")
    assert api.requests == []


def test_retry_encodes_and_checks_both_ids(api: MockAPI, client: Lettermint) -> None:
    api.json(202, QUEUED)
    client.webhooks.deliveries.retry("a/b", "c d")
    assert api.last.url.raw_path == b"/v1/webhooks/a%2Fb/deliveries/c%20d/retry"
    with pytest.raises(LettermintConfigError, match=r"^webhooks\.deliveries\.retry: webhookId"):
        client.webhooks.deliveries.retry("", "dl1")
    with pytest.raises(LettermintConfigError, match=r"^webhooks\.deliveries\.retry: deliveryId"):
        client.webhooks.deliveries.retry("w1", "..")
    assert len(api.requests) == 1


def test_a_delivery_that_cannot_be_retried_is_a_conflict(api: MockAPI, client: Lettermint) -> None:
    body = {
        "error": {
            "code": "WEBHOOK_DELIVERY_NOT_RETRYABLE",
            "message": "Only failed deliveries can be retried.",
        }
    }
    api.json(409, body)
    with pytest.raises(ConflictError) as caught:
        client.webhooks.deliveries.retry("w1", "dl1")
    assert isinstance(caught.value, APIError)
    assert (caught.value.status, caught.value.code, caught.value.body) == (
        409,
        "WEBHOOK_DELIVERY_NOT_RETRYABLE",
        body,
    )


@pytest.mark.parametrize(
    ("status", "body", "cls", "code"),
    [
        (404, {"message": "Not found."}, NotFoundError, None),
        (
            403,
            {"error": {"code": "FORBIDDEN", "message": "Forbidden."}},
            PermissionDeniedError,
            "FORBIDDEN",
        ),
        (403, {"message": "This action is unauthorized."}, PermissionDeniedError, None),
        (429, {"message": "Too Many Attempts."}, RateLimitError, None),
        (
            429,
            {"error": {"code": "RATE_LIMITED", "message": "Slow down."}},
            RateLimitError,
            "RATE_LIMITED",
        ),
    ],
)
def test_retry_errors_in_either_body_shape(
    api: MockAPI, client: Lettermint, status: int, body: Any, cls: type[APIError], code: str | None
) -> None:
    api.json(status, body, **{"Retry-After": "7"})
    with pytest.raises(cls) as caught:
        client.webhooks.deliveries.retry("w1", "dl1")
    assert type(caught.value) is cls
    assert (caught.value.status, caught.value.code, caught.value.body) == (status, code, body)
    if cls is RateLimitError:
        assert caught.value.retry_after == 7  # type: ignore[attr-defined]


@pytest.mark.anyio
async def test_async_retry(api: MockAPI, aclient: AsyncLettermint) -> None:
    api.json(202, QUEUED)
    result: RetryWebhookDeliveryResponse = await aclient.webhooks.deliveries.retry("w1", "dl1")
    assert result == QUEUED
    assert api.last.method == "POST"
    assert str(api.last.url) == f"{BASE_URL}/webhooks/w1/deliveries/dl1/retry"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert api.last.content == b""


@pytest.mark.parametrize("next_retry_at", ["2026-10-18T12:05:00Z", None])
def test_deliveries_carry_next_retry_at(
    api: MockAPI, client: Lettermint, next_retry_at: str | None
) -> None:
    api.json(200, {"id": "dl1", "status": "failed", "next_retry_at": next_retry_at})
    delivery: WebhookDeliveryData = client.webhooks.deliveries.retrieve("w1", "dl1")
    assert delivery["next_retry_at"] == next_retry_at
    api.json(200, {"data": [{"id": "dl1", "next_retry_at": next_retry_at}], "next_cursor": None})
    page = client.webhooks.deliveries.list("w1")
    assert page["data"][0]["next_retry_at"] == next_retry_at


def test_deliveries_can_fail_with_a_connection_error(api: MockAPI, client: Lettermint) -> None:
    api.json(200, {"id": "dl1", "status": "connection_error", "next_retry_at": None})
    assert client.webhooks.deliveries.retrieve("w1", "dl1")["status"] == "connection_error"


def test_create_and_update_send_the_exclusion_scopes(api: MockAPI, client: Lettermint) -> None:
    created: StoreWebhookData = {
        "name": "All but staging",
        "url": "https://acme.test/hook",
        "events": ["message.delivered"],
        "scope": "except_projects",
        "project_ids": ["p-staging"],
    }
    api.json(201, {"data": {"id": "w1"}, "message": "Created."})
    client.webhooks.create(created)
    assert api.body() == created
    updated: UpdateWebhookData = {"scope": "except_routes", "route_ids": ["r-test"]}
    api.json(200, {"data": {"id": "w1"}, "message": "Updated."})
    client.webhooks.update("w1", updated)
    assert api.last.method == "PUT"
    assert api.body() == {"scope": "except_routes", "route_ids": ["r-test"]}


# ``Test*`` types are used through the module, so pytest does not collect them as test classes.
TEST_QUEUED: lm_types.TestWebhookResponse = {
    "message": "Test webhook dispatched.",
    "delivery_id": "dl9",
}


def test_webhook_test_without_a_body_sends_no_body(api: MockAPI, client: Lettermint) -> None:
    api.json(200, TEST_QUEUED)
    result: lm_types.TestWebhookResponse = client.webhooks.test("w1")
    assert result == TEST_QUEUED
    assert api.last.method == "POST"
    assert str(api.last.url) == f"{BASE_URL}/webhooks/w1/test"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert "x-lettermint-token" not in api.last.headers
    assert "idempotency-key" not in api.last.headers
    assert api.last.content == b""
    assert "content-type" not in api.last.headers
    client.webhooks.test("w1", None)
    assert api.last.content == b""


@pytest.mark.parametrize(
    "body",
    [
        {"event": "message.delivered"},
        {"event": "message.inbound", "email": "jane@example.com"},
        {"event": "message.delivered", "email": None},
        {"email": "jane@example.com"},
        {},
    ],
)
def test_webhook_test_sends_the_sample_event_as_json(
    api: MockAPI, client: Lettermint, body: lm_types.TestWebhookData
) -> None:
    api.json(200, TEST_QUEUED)
    assert client.webhooks.test("w1", body) == TEST_QUEUED
    assert api.last.method == "POST"
    assert str(api.last.url) == f"{BASE_URL}/webhooks/w1/test"
    assert api.last.headers["content-type"] == "application/json"
    assert api.body() == body


def test_webhook_test_keeps_its_signature_for_existing_calls() -> None:
    for cls in (Lettermint, AsyncLettermint):
        client = cls(team_token=TEAM_TOKEN)
        parameters = inspect.signature(client.webhooks.test).parameters
        assert list(parameters) == ["webhook_id", "body", "timeout"]
        assert parameters["body"].default is None
        assert parameters["timeout"].kind is inspect.Parameter.KEYWORD_ONLY


def test_webhook_test_needs_the_team_token(api: MockAPI) -> None:
    sending_only = Lettermint(SENDING_TOKEN, base_url=BASE_URL, http_client=api.sync_client())
    with pytest.raises(LettermintConfigError, match=r"^webhooks\.test needs team_token"):
        sending_only.webhooks.test("w1", {"event": "message.delivered"})
    assert api.requests == []


def test_an_invalid_sample_request_is_a_validation_error(api: MockAPI, client: Lettermint) -> None:
    api.json(
        422,
        {
            "message": "The selected event is invalid.",
            "errors": {"event": ["The selected event is invalid."]},
        },
    )
    with pytest.raises(ValidationError) as caught:
        client.webhooks.test("w1", {"event": "message.bounced"})
    assert caught.value.status == 422
    assert caught.value.errors == {"event": ["The selected event is invalid."]}


@pytest.mark.anyio
async def test_async_webhook_test(api: MockAPI, aclient: AsyncLettermint) -> None:
    api.json(200, TEST_QUEUED)
    assert await aclient.webhooks.test("w1") == TEST_QUEUED
    assert api.last.content == b""
    assert "content-type" not in api.last.headers
    assert await aclient.webhooks.test("w1", {"event": "message.delivered"}) == TEST_QUEUED
    assert api.body() == {"event": "message.delivered"}
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
