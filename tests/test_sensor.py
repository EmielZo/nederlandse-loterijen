"""The optional entities and bus event that make results usable in automations."""

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component

from custom_components.mijn_loten.runtime import EVENT_RESULT, LotteryTracker
from custom_components.mijn_loten.sensor import _amount

from test_mijn_loten import public_page


def test_amount_reads_the_dutch_label():
    assert _amount("€ 7.500.000") == 7500000
    assert _amount("€ 12,50") == 12.5
    assert _amount(None) is None


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.freeze_time("2026-11-10T22:30:00+01:00")
async def test_ticket_sensors_follow_results_and_fire_one_event(hass: HomeAssistant, hass_ws_client, monkeypatch):
    monkeypatch.setattr(LotteryTracker, "_refresh_jackpot", AsyncMock())
    monkeypatch.setattr(LotteryTracker, "refresh", AsyncMock())
    assert await async_setup_component(hass, "http", {"http": {}})
    flow = await hass.config_entries.flow.async_init("mijn_loten", context={"source": config_entries.SOURCE_USER})
    entry = (await hass.config_entries.flow.async_configure(flow["flow_id"], {}))["result"]
    await hass.async_block_till_done()
    tracker = entry.runtime_data
    assert hass.states.get("sensor.nederlandse_loterijen_volgende_trekking").state == "unknown"
    assert hass.states.get("sensor.nederlandse_loterijen_jackpot_staatsloterij").state == "unknown"

    client = await hass_ws_client(hass)

    async def command(kind, **fields):
        await client.send_json_auto_id({"type": f"mijn_loten/{kind}", **fields})
        answer = await client.receive_json()
        assert answer["success"], answer
        return answer["result"]

    numbers = ["AB12341", *(f"XY9874{last}" for last in range(10) if last != 1)]
    await command(
        "add", product="staats", lot_type="straatje", numbers=numbers,
        draw_date="2026-11-10", name="Oma AB12341",
    )
    await command("add", product="staats", number="ZZ00000", draw_date="2026-11-10")
    await hass.async_block_till_done()
    winner_id, loser_id = tracker.data["tickets"]
    registry = er.async_get(hass)
    winner = registry.async_get_entity_id("sensor", "mijn_loten", f"{entry.entry_id}_ticket_{winner_id}")
    loser = registry.async_get_entity_id("sensor", "mijn_loten", f"{entry.entry_id}_ticket_{loser_id}")
    assert hass.states.get(winner).state == hass.states.get(loser).state == "waiting"
    next_draw = hass.states.get("sensor.nederlandse_loterijen_volgende_trekking")
    assert next_draw.state == "2026-11-10" and next_draw.attributes["tickets"] == 2

    events = []
    hass.bus.async_listen(EVENT_RESULT, events.append)
    monkeypatch.undo()
    monkeypatch.setattr(LotteryTracker, "_refresh_jackpot", AsyncMock())
    tracker.jackpots["staats"] = {
        "amount": "€ 7.500.000", "date": "2026-12-10", "expires_at": "2026-12-10T22:00:00+01:00",
    }
    with patch.object(tracker, "_get_page", AsyncMock(return_value=public_page())):
        await tracker.refresh()
        await tracker.refresh()
    await hass.async_block_till_done()

    assert hass.states.get(winner).state == "won"
    assert hass.states.get(winner).attributes["details"] == ["€ 2.001,00"]
    assert hass.states.get(loser).state == "none"
    assert hass.states.get("sensor.nederlandse_loterijen_volgende_trekking").state == "unknown"
    jackpot = hass.states.get("sensor.nederlandse_loterijen_jackpot_staatsloterij")
    assert float(jackpot.state) == 7500000 and jackpot.attributes["draw_date"] == "2026-12-10"
    assert len(events) == 1
    data = events[0].data
    assert (data["product"], data["status"], data["won"]) == ("staats", "won", True)
    assert (data["tickets"], data["winning_tickets"], data["details"]) == (2, 1, ["€ 2.001,00"])
    assert data["notify"] is True
    assert "AB12341" in str(tracker.data["tickets"][winner_id]["result"]["details"])
    public_result = str((data, hass.states.get(winner).as_dict(), hass.states.get(loser).as_dict()))
    assert all(number not in public_result for number in [*numbers, "ZZ00000"])

    await command("remove", ticket_id=loser_id)
    await hass.async_block_till_done()
    assert hass.states.get(loser) is None
    assert er.async_get(hass).async_get(loser) is None
    assert hass.states.get(winner).state == "won"

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert not tracker.update_listeners

    restarted = LotteryTracker(hass, None)
    await restarted.load()
    await restarted.add({"product": "staats", "number": "XY10003", "draw_date": "2026-11-10"})
    with patch.object(restarted, "_get_page", AsyncMock(return_value=public_page())):
        await restarted.refresh()
    await hass.async_block_till_done()
    assert any(ticket["number"] == "XY10003" and ticket["result"]["status"] == "none"
               for ticket in restarted.data["tickets"].values())
    assert len(events) == 1


@pytest.mark.freeze_time("2026-11-10T22:30:00+01:00")
async def test_lottery_without_notifications_still_reports_but_stays_quiet(hass: HomeAssistant):
    tracker = LotteryTracker(hass, None)
    await tracker.load()
    notify = AsyncMock()
    hass.services.async_register("notify", "mobile_app_test", notify)
    await tracker.configure(["mobile_app_test"], "all", overlay=True, products=["postcode"])
    assert tracker.data["settings"]["notify_products"] == ["postcode"]
    await tracker.add({"product": "staats", "number": "AB12341", "draw_date": "2026-11-10"})
    events, celebrations = [], []
    hass.bus.async_listen(EVENT_RESULT, events.append)
    tracker.celebration_listeners.add(celebrations.append)
    with patch.object(tracker, "_get_page", AsyncMock(return_value=public_page())), \
            patch.object(tracker, "_refresh_jackpot", AsyncMock()):
        await tracker.refresh()
    await hass.async_block_till_done()
    assert [event.data["notify"] for event in events] == [False]
    assert events[0].data["won"] is True
    assert not celebrations and not notify.await_count and not tracker.data["outbox"]

    await tracker.configure(["mobile_app_test"], "all")
    assert tracker.data["settings"]["notify_products"] == ["postcode"]
