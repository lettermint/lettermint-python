"""``messages``: ``resend`` (the request, both tokens, idempotency and the errors of the
endpoint), and the malware found in an inbound message."""

from __future__ import annotations

import pytest

from lettermint import (
    APIError,
    AsyncLettermint,
    Lettermint,
    LettermintConfigError,
    LettermintValidationError,
    RateLimitError,
)
from lettermint.types import (
    ListMessageEventsResponse,
    MessageData,
    MessageMalwareData,
    PendingSendMailResponse,
)

from .conftest import BASE_URL, SENDING_TOKEN, TEAM_TOKEN, MockAPI

ACCEPTED = {"message_id": "m2", "status": "pending"}


def test_resend_without_a_body_resends_to_every_recipient(api: MockAPI, client: Lettermint) -> None:
    api.json(202, ACCEPTED)
    result: PendingSendMailResponse = client.messages.resend("m1")
    assert result == ACCEPTED
    assert api.last.method == "POST"
    assert str(api.last.url) == f"{BASE_URL}/messages/m1/resend"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert "x-lettermint-token" not in api.last.headers
    assert api.last.content == b""
    assert "content-type" not in api.last.headers
    assert "idempotency-key" not in api.last.headers


def test_resend_to_chosen_recipients(api: MockAPI, client: Lettermint) -> None:
    api.json(202, ACCEPTED)
    client.messages.resend("m1", {"recipients": ["jane@example.test", "john@example.test"]})
    assert api.last.headers["content-type"] == "application/json"
    assert api.body() == {"recipients": ["jane@example.test", "john@example.test"]}


def test_resend_with_an_empty_body_sends_an_empty_object(api: MockAPI, client: Lettermint) -> None:
    api.json(202, ACCEPTED)
    client.messages.resend("m1", {})
    assert api.body() == {}


def test_resend_takes_an_idempotency_key(api: MockAPI, client: Lettermint) -> None:
    api.json(202, ACCEPTED)
    client.messages.resend("m1", idempotency_key="resend-m1")
    assert api.last.headers["idempotency-key"] == "resend-m1"
    client.messages.resend("m1", {"recipients": ["jane@example.test"]}, idempotency_key="k2")
    assert api.last.headers["idempotency-key"] == "k2"
    assert api.body() == {"recipients": ["jane@example.test"]}
    with pytest.raises(LettermintValidationError) as caught:
        client.messages.resend("m1", idempotency_key="")
    assert caught.value.field == "idempotency_key"
    assert len(api.requests) == 2


def test_resend_encodes_and_checks_the_message_id(api: MockAPI, client: Lettermint) -> None:
    api.json(202, ACCEPTED)
    client.messages.resend("a/b c")
    assert api.last.url.raw_path == b"/v1/messages/a%2Fb%20c/resend"
    with pytest.raises(LettermintConfigError, match=r"^messages\.resend: messageId must be"):
        client.messages.resend("")
    assert len(api.requests) == 1


def test_resend_accepts_the_sending_token(api: MockAPI) -> None:
    api.json(202, ACCEPTED)
    sending_only = Lettermint(SENDING_TOKEN, base_url=BASE_URL, http_client=api.sync_client())
    sending_only.messages.resend("m1")
    assert api.last.headers["x-lettermint-token"] == SENDING_TOKEN
    assert "authorization" not in api.last.headers


def test_resend_of_a_message_whose_content_is_gone_is_an_api_error(
    api: MockAPI, client: Lettermint
) -> None:
    body = {
        "error": {
            "code": "MESSAGE_CONTENT_UNAVAILABLE",
            "message": "The content of this message is no longer retained.",
        }
    }
    api.json(410, body)
    with pytest.raises(APIError) as caught:
        client.messages.resend("m1")
    assert type(caught.value) is APIError
    assert (caught.value.status, caught.value.code, caught.value.body) == (
        410,
        "MESSAGE_CONTENT_UNAVAILABLE",
        body,
    )


def test_resend_limit_is_a_rate_limit_error(api: MockAPI, client: Lettermint) -> None:
    api.json(
        429,
        {"error": {"code": "RESEND_LIMIT_REACHED", "message": "Resend limit reached."}},
    )
    with pytest.raises(RateLimitError) as caught:
        client.messages.resend("m1")
    assert caught.value.code == "RESEND_LIMIT_REACHED"


@pytest.mark.anyio
async def test_async_resend(api: MockAPI, aclient: AsyncLettermint) -> None:
    api.json(202, ACCEPTED)
    result: PendingSendMailResponse = await aclient.messages.resend(
        "m1", {"recipients": ["jane@example.test"]}, idempotency_key="resend-m1"
    )
    assert result == ACCEPTED
    assert str(api.last.url) == f"{BASE_URL}/messages/m1/resend"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"
    assert api.last.headers["idempotency-key"] == "resend-m1"
    assert api.body() == {"recipients": ["jane@example.test"]}
    await aclient.messages.resend("m1")
    assert api.last.content == b""


MALWARE: MessageMalwareData = {
    "signatures": ["Win.Trojan.Agent-123", "Eicar-Test-Signature"],
    "detections": [
        {
            "signature": "Win.Trojan.Agent-123",
            "kind": "trojan",
            "platform": "win",
            "family": "Agent",
        },
        {"signature": "Eicar-Test-Signature", "kind": "test", "platform": None, "family": None},
    ],
}

INBOUND: MessageData = {
    "id": "m1",
    "type": "inbound",
    "status": "quarantined",
    "delivery_mode": "live",
    "sandbox_result": None,
    "status_changed_at": "2026-12-01T09:00:00Z",
    "scheduled_at": None,
    "tag": None,
    "tags": [],
    "from_email": "sender@example.test",
    "from_name": None,
    "reply_to": None,
    "subject": "Invoice",
    "to": None,
    "cc": None,
    "bcc": None,
    "attachments": None,
    "metadata": None,
    "route_id": "r1",
    "created_at": "2026-12-01T09:00:00Z",
    "malware": MALWARE,
}


def test_retrieve_returns_the_malware_of_an_inbound_message(
    api: MockAPI, client: Lettermint
) -> None:
    api.json(200, INBOUND)
    message: MessageData = client.messages.retrieve("m1")
    assert message == INBOUND
    malware = message.get("malware")
    assert malware is not None
    assert malware["signatures"] == ["Win.Trojan.Agent-123", "Eicar-Test-Signature"]
    assert [d["kind"] for d in malware["detections"]] == ["trojan", "test"]
    assert malware["detections"][1]["platform"] is None
    assert str(api.last.url) == f"{BASE_URL}/messages/m1"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"


def test_retrieve_leaves_out_malware_when_none_was_found(api: MockAPI, client: Lettermint) -> None:
    clean = {key: value for key, value in INBOUND.items() if key != "malware"}
    api.json(200, clean)
    assert "malware" not in client.messages.retrieve("m1")


def test_events_include_the_malware_detection(api: MockAPI, client: Lettermint) -> None:
    page: ListMessageEventsResponse = {
        "data": [
            {
                "message_id": "m1",
                "event": "inbound_malware_detected",
                "tag": None,
                "tags": [],
                "metadata": {"signatures": ["Eicar-Test-Signature"]},
                "timestamp": "2026-12-01T09:00:00Z",
            }
        ],
        "path": f"{BASE_URL}/messages/m1/events",
        "per_page": 30,
        "next_cursor": None,
        "next_page_url": None,
        "prev_cursor": None,
        "prev_page_url": None,
    }
    api.json(200, page)
    events = client.messages.events("m1")
    assert [event["event"] for event in events["data"]] == ["inbound_malware_detected"]


@pytest.mark.anyio
async def test_async_retrieve_returns_the_malware(api: MockAPI, aclient: AsyncLettermint) -> None:
    api.json(200, INBOUND)
    message = await aclient.messages.retrieve("m1")
    assert message.get("malware") == MALWARE
