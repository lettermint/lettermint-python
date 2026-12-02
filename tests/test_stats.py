"""``stats.retrieve``: the totals with and without the spam complaint rate."""

from __future__ import annotations

import pytest

from lettermint import AsyncLettermint, Lettermint
from lettermint.types import StatsData, StatsTotalsData

from .conftest import BASE_URL, TEAM_TOKEN, MockAPI

TOTALS: StatsTotalsData = {
    "sent": 1000,
    "delivered": 990,
    "hard_bounced": 4,
    "spam_complaints": 2,
    "complaint_rate": 0.002,
    "opened": None,
    "clicked": None,
    "inbound": {"received": 0},
    "transactional": None,
    "broadcast": None,
    "effective_opened": None,
    "machine_opened": None,
    "machine_clicked": None,
}

STATS: StatsData = {"from": "2026-11-01", "to": "2026-11-30", "totals": TOTALS, "daily": []}


def test_retrieve_returns_the_complaint_rate(api: MockAPI, client: Lettermint) -> None:
    api.json(200, STATS)
    stats: StatsData = client.stats.retrieve({"from": "2026-11-01", "to": "2026-11-30"})
    assert stats == STATS
    assert stats["totals"].get("complaint_rate") == 0.002
    assert api.last.method == "GET"
    assert str(api.last.url) == f"{BASE_URL}/stats?from=2026-11-01&to=2026-11-30"
    assert api.last.headers["authorization"] == f"Bearer {TEAM_TOKEN}"


def test_the_complaint_rate_can_be_null(api: MockAPI, client: Lettermint) -> None:
    api.json(200, {**STATS, "totals": {**TOTALS, "complaint_rate": None}})
    stats = client.stats.retrieve({"from": "2026-11-01", "to": "2026-11-30"})
    assert "complaint_rate" in stats["totals"]
    assert stats["totals"].get("complaint_rate") is None


def test_the_complaint_rate_can_be_absent(api: MockAPI, client: Lettermint) -> None:
    totals = {key: value for key, value in TOTALS.items() if key != "complaint_rate"}
    api.json(200, {**STATS, "totals": totals})
    stats = client.stats.retrieve({"from": "2026-11-01", "to": "2026-11-30"})
    assert "complaint_rate" not in stats["totals"]
    assert stats["totals"]["spam_complaints"] == 2


@pytest.mark.anyio
async def test_async_retrieve_returns_the_complaint_rate(
    api: MockAPI, aclient: AsyncLettermint
) -> None:
    api.json(200, STATS)
    stats = await aclient.stats.retrieve({"from": "2026-11-01", "to": "2026-11-30"})
    assert stats["totals"].get("complaint_rate") == 0.002
