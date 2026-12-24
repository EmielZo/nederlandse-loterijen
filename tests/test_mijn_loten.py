"""Regression tests for prize matching, public availability and mobile notifications."""

from contextlib import asynccontextmanager
from datetime import date, datetime
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant import config_entries
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.mijn_loten import CARD_MODULE, CARD_URL
from custom_components.mijn_loten.results import (
    EUROJACKPOT_HOME, EUROJACKPOT_TIERS, EUROJACKPOT_URL, EURO_POULE_API, EURO_POULE_URL, STAATS_URL, SourceFormatError,
    match_eurojackpot, match_postcode, match_staats, match_staats_entry,
    parse_euro_poule, parse_eurojackpot, parse_eurojackpot_jackpot, parse_staats, parse_staats_jackpot,
    postcode_draw_codes, postcode_draw_date,
)
from custom_components.mijn_loten.runtime import LotteryTracker


def eurojackpot_page(day):
    balls = "".join(
        f'<li class="winning-numbers__item{modifier}"><winning-number-animation '
        f':winning-number="{number}"></winning-number-animation></li>'
        for number, modifier in [(11, ""), (33, ""), (38, ""), (42, ""), (47, ""),
                                 (11, " winning-numbers__item--bonus"), (12, " winning-numbers__item--bonus")]
    )
    prizes = "".join(
        f'<tr><th class="prize-table__winning-title">{main} getal{"len" if main != 1 else ""} '
        f'+ {bonus} bonusgetal{"len" if bonus != 1 else ""} goed</th>'
        '<td class="prize-table__winning-sum">€ 19,80</td></tr>'
        for main, bonus in EUROJACKPOT_TIERS
    )
    return f'<select id="draw-select"><option value="{day}" selected></option></select><ul>{balls}</ul><table>{prizes}</table>'


def test_eurojackpot_date_and_prizes():
    page = eurojackpot_page("2026-12-08")
    assert parse_eurojackpot(page, "2026-12-04") is None
    draw = parse_eurojackpot(page, "2026-12-08")
    with pytest.raises(SourceFormatError):
        parse_eurojackpot(page.replace("€ 19,80", "Onbekend", 1), "2026-12-08")
    assert match_eurojackpot(draw, {"euro_numbers": [2, 4, 6, 8, 10], "euro_bonus": [7, 9]})["status"] == "none"
    win = match_eurojackpot(draw, {"euro_numbers": [3, 5, 7, 11, 33], "euro_bonus": [10, 11]})
    assert win["details"] == ["€ 19,80", "2 van 5 getallen en 1 van 2 bonusgetallen goed"]
    assert win["url"] == f"{EUROJACKPOT_URL}?date=2026-12-08"


async def test_recurring_eurojackpot_checks_both_draws_and_notifies_once_per_draw(hass):
    tracker = LotteryTracker(hass, None)
    await tracker.load()
    tracker.data["settings"].update(mode="all", targets=["mobile_app_test"])
    data = {
        "draw_date": "2026-12-08", "play_mode": "subscription", "weekdays": [1, 4],
        "euro_numbers": [3, 5, 7, 11, 33], "euro_bonus": [10, 11],
    }
    today = date(2026, 12, 8)
    with pytest.raises(ValueError, match="vaste speeldagen"):
        await tracker._add_eurojackpot({**data, "weekdays": [4]}, today)
    await tracker._add_eurojackpot(data, today)
    with pytest.raises(ValueError, match="staat al"):
        await tracker._add_eurojackpot({**data, "draw_date": "2026-12-11", "play_mode": "single"}, today)
    tickets = list(tracker.data["tickets"].values())
    assert len(tickets) == 1
    with patch.object(tracker, "_get_page", AsyncMock(side_effect=lambda url, **_: eurojackpot_page(url[-10:]))) as fetch:
        for day in ("2026-12-08", "2026-12-11"):
            before = datetime.fromisoformat(f"{day}T21:59:00+01:00")
            after = datetime.fromisoformat(f"{day}T22:10:00+01:00")
            assert await tracker._eurojackpot(tickets, before, False) == []
            changes = await tracker._eurojackpot(tickets, after, False)
            tracker._apply("eurojackpot", changes, after)
            assert await tracker._eurojackpot(tickets, after, False) == []
        assert fetch.await_count == 2
    assert list(tickets[0]["history"]) == ["2026-12-08", "2026-12-11"]
    assert all(result["status"] == "won" for result in tickets[0]["history"].values())
    assert set(tracker.data["outbox"]) == {"eurojackpot-2026-12-08", "eurojackpot-2026-12-11"}


def poule_payload(status, share):
    return {
        "drawStatus": status,
        "pouleGameInformation": {
            "drawDate": "2026-12-08T19:00:00+01:00", "numberOfShares": 2,
            "totalNumberOfSharesInPouleGame": 10, "totalWinningsNetPerShare": share,
        },
    }


async def test_official_poule_session_and_payout(hass):
    tracker = LotteryTracker(hass, None)
    assert parse_euro_poule(poule_payload("CLOSED_FOR_SALES", None))["status"] == "waiting"
    assert parse_euro_poule(poule_payload("PUBLISHED", 0))["status"] == "none"
    with pytest.raises(SourceFormatError):
        parse_euro_poule(poule_payload("PUBLISHED", None))
    payload = poule_payload("PUBLISHED", 1239)

    @asynccontextmanager
    async def get(url, **kwargs):
        if url == EURO_POULE_URL:
            yield SimpleNamespace(
                raise_for_status=Mock(), cookies={"verification": SimpleNamespace(value="test-cookie")},
                text=AsyncMock(return_value='<script>window.RequestVerificationToken = "test-token";</script>'),
            )
        else:
            assert url == EURO_POULE_API
            assert kwargs["params"] == {"wagerId": "1234"}
            assert kwargs["headers"]["RequestVerificationToken"] == "test-token"
            assert kwargs["cookies"] == {"verification": "test-cookie"}
            yield SimpleNamespace(status=200, json=AsyncMock(return_value=payload))

    with patch.object(tracker.session, "get", get):
        result = await tracker._poule_result("1234")
    assert result["details"] == ["€ 24,78 netto", "Jouw aandelen: 2 van 10"]
    assert result["url"] == EURO_POULE_URL


async def test_staats_jackpot_updates_automatically(hass):
    tracker = LotteryTracker(hass, None)
    page = '<script data-nuxt-data="nuxt-app">' + json.dumps([
        "JackpotContentBlockViewModel", {"_type": 0, "jackpotAmount": 2, "draw": 3},
        750000000, {"gameType": 4, "drawDate": 5, "publishDateTime": 6}, "Regulier",
        "2026-12-10T18:05:00+01:00", "2026-12-10T22:00:00+01:00",
    ]) + '</script>'
    now = datetime.fromisoformat("2026-12-10T21:40:00+01:00")
    published = datetime.fromisoformat("2026-12-10T22:00:00+01:00")
    assert parse_staats_jackpot(page, published) is None
    with patch.object(tracker, "_get_page", AsyncMock(side_effect=[page, page.replace("2026-12-10", "2027-01-10")])) as fetch:
        await tracker._refresh_jackpot(now)
        assert tracker.current_jackpot(now)["amount"] == "€ 7.500.000"
        await tracker._refresh_jackpot(datetime.fromisoformat("2026-12-10T21:50:00+01:00"))
        assert fetch.await_count == 1
        assert tracker.current_jackpot(published) is None
        await tracker._refresh_jackpot(published)
        assert tracker.current_jackpot(published)["date"] == "2027-01-10"


async def test_eurojackpot_amount_and_poll_are_independent(hass):
    tracker = LotteryTracker(hass, None)
    page = '<script data-nuxt-data="nuxt-app">' + json.dumps([
        "HomePageUpcomingDrawInfoFuture", {"_type": 0, "jackpotAmount": 2, "drawDateTime": 3},
        3100000000, "2026-12-11T19:00:00+01:00",
    ]) + '</script>'
    now = datetime.fromisoformat("2026-12-08T22:20:00+01:00")
    draw = datetime.fromisoformat("2026-12-11T19:00:00+01:00")
    assert parse_eurojackpot_jackpot(page, draw) is None
    with patch.object(tracker, "_get_page", AsyncMock(return_value=page)) as fetch:
        tracker.last_jackpot_poll["staats"] = now
        await tracker._refresh_jackpot(now, "eurojackpot")
        await tracker._refresh_jackpot(now, "eurojackpot")
        fetch.assert_awaited_once_with(EUROJACKPOT_HOME)
        assert tracker.current_jackpot(now, "eurojackpot")["amount"] == "€ 31.000.000"
        assert tracker.current_jackpot(now, "eurojackpot")["date"] == "2026-12-11"
        assert tracker.current_jackpot(draw, "eurojackpot") is None


def entry_row(letters, numbers, whole, part, in_kind=()):
    return {
        "ticketNumber": {"letters": letters, "numbers": numbers},
        "winningDetails": {
            "winningsPerTicket": whole, "winningsPerTicketFractional": part,
            "prizeInKindDetailsTicket": list(in_kind), "prizeInKindDetailsTicketFractional": [],
        },
    }


def groups(*rows):
    return [{"digit": digit, "prizeRows": list(rows) if digit == 1 else []} for digit in range(10)]


def public_page():
    flat = []

    def store(value):
        index = len(flat)
        flat.append(None)
        if isinstance(value, dict):
            value = {key: store(item) for key, item in value.items()}
        if isinstance(value, list):
            value = [store(item) for item in value]
        flat[index] = value
        return index

    store({
        "_pageType": "DrawResultPageViewModel",
        "draw": {
            "drawDate": "2026-11-10T18:05:00+01:00", "publishDateTime": "2026-11-10T22:00:00+01:00",
            "fractionType": "ONE_FIFTH", "hasXl": True,
        },
        "canonical": f"{STAATS_URL}/10-november-trekking",
        "hideDrawResults": False,
        "draws": [],
        "drawResults": groups(
            entry_row("..", "....1", 500, 100),
            entry_row("..", "12341", 10000, 2000),
            entry_row("AB", "12341", 1000500, 200100),
            entry_row("CA", "12351", 0, 1500, [{"name": "Auto", "numberOfPrizesWon": 1}]),
        ),
        "xlDrawResults": groups(entry_row("..", "1234.", 25000, 5000)),
    })
    return f'<script type="application/json" data-nuxt-data="nuxt-app">{json.dumps(flat)}</script>'


@pytest.mark.parametrize(("number", "fraction", "xl", "details"), [
    ("AB12341", "whole", False, ["€ 10.005,00"]),
    ("ZZ12341", "ONE_FIFTH", True, ["€ 20,00", "XL: € 50,00"]),
    ("ZZ00001", "whole", False, ["€ 5,00"]),
    ("CA12351", "whole", False, ["Auto"]),
    ("CA12351", "ONE_FIFTH", False, ["€ 15,00"]),
    ("ZZ00000", "whole", False, []),
])
def test_prizes(number, fraction, xl, details):
    draw = parse_staats(public_page())
    payload = {"draw_date": "2026-11-10", "number": number, "fraction": fraction, "xl": xl}
    checked = match_staats(draw, payload, datetime.fromisoformat("2026-11-10T22:10:00+01:00"))
    assert checked["details"] == details
    assert checked["status"] == ("won" if details else "none")


def test_date_and_publication_are_required():
    draw = parse_staats(public_page())
    payload = {"draw_date": "2026-11-10", "number": "AB12341", "fraction": "whole", "xl": False}
    assert match_staats(draw, payload, datetime.fromisoformat("2026-11-10T21:59:00+01:00"))["status"] == "waiting"
    payload["draw_date"] = "2026-12-10"
    assert match_staats(draw, payload, datetime.fromisoformat("2026-12-10T23:00:00+01:00"))["status"] == "waiting"
    payload["draw_date"] = "2026-11-10"
    draw.regular.pop()
    with pytest.raises(SourceFormatError):
        match_staats(draw, payload, datetime.fromisoformat("2026-12-10T23:00:00+01:00"))


def test_postcode_requires_published_month():
    page = """
      <select><option value="P_MT_P202612">Niet de uitslagenlijst</option></select>
      <select id="drawcodeselector">
        <option value="P_MT_P202611">November</option>
        <option value="P_BG_P202607">Bonustrekking</option>
        <option value="P_ET_P202613">13e trekking</option>
        <option value="P_MT_P202610">Oktober</option>
      </select>
    """
    assert postcode_draw_codes(page) == {
        "monthly": ["P_MT_P202610", "P_MT_P202611"], "bonus": ["P_BG_P202607"],
        "thirteenth": ["P_ET_P202613"],
    }
    assert postcode_draw_date("P_MT_P202602") == "2026-02-28"
    assert postcode_draw_date("P_ET_P202613") == "2026-06-30"
    assert postcode_draw_date("P_BG_P202607") == "2026-07-15"
    assert postcode_draw_date("P_ET_P202614") == "2027-01-01"
    assert postcode_draw_date("P_MT_P202612") == "2027-01-01"
    assert postcode_draw_date("P_MT_P202702") == "2027-02-28"
    assert postcode_draw_date("P_MT_P202712") == "2028-01-01"
    assert postcode_draw_date("P_ET_P202713") == "2027-06-30"
    assert postcode_draw_date("P_ET_P202714") == "2028-01-01"
    assert postcode_draw_date("P_BG_P202707") is None
    assert postcode_draw_date("P_BG_P202606") is None
    with pytest.raises(SourceFormatError):
        postcode_draw_codes("<html></html>")
    with pytest.raises(SourceFormatError):
        match_postcode({"prizeCount": 0}, "P_MT_P202611")
    won = {
        "prizeCount": 1, "wonPrizes": [{"description": "Prijs PL", "hasWon": True}],
        "enrichedData": [{"prizeTitle": "Prijs"}],
    }
    assert match_postcode(won, "P_MT_P202611")["details"] == ["Prijs"]
    assert match_postcode(won, "P_MT_P202611")["status"] == "postcode_win"
    assert match_postcode(won, "P_ET_P202613")["label"] == "13e trekking 2026"
    assert match_postcode(won, "P_ET_P202614")["label"] == "14e trekking 2026"
    assert match_postcode(won, "P_BG_P202607")["label"] == "Bonustrekking 2026"
    assert match_postcode({"prizeCount": 0, "wonPrizes": [], "enrichedData": []}, "P_MT_P202611")["status"] == "none"


def test_straatje_lists_each_matching_full_ticket_number():
    draw = parse_staats(public_page())
    payload = {
        "draw_date": "2026-11-10", "number": "AB12341", "fraction": "ONE_FIFTH",
        "xl": True, "numbers": ["AB12341", "ZZ00002"],
    }
    result = match_staats_entry(draw, payload, datetime.fromisoformat("2026-11-10T23:00:00+01:00"))
    assert result["status"] == "won"
    assert result["details"] == ["Prijs op 1 van 2 loten", "AB12341: € 2.001,00, XL: € 50,00"]


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.freeze_time("2026-12-08T15:00:00+01:00")
async def test_setup_storage_and_clickable_notification(
    hass: HomeAssistant, hass_ws_client, aiohttp_client, hass_read_only_access_token, monkeypatch,
):
    monkeypatch.setattr(LotteryTracker, "_refresh_jackpot", AsyncMock())
    assert await async_setup_component(hass, "http", {"http": {}})
    result = await hass.config_entries.flow.async_init(
        "mijn_loten", context={"source": config_entries.SOURCE_USER},
    )
    assert result["type"] == "form"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    await hass.async_block_till_done()
    entry = result["result"]
    assert entry.state is config_entries.ConfigEntryState.LOADED
    assert entry.title == "Nederlandse Loterijen"
    panels = hass.data["frontend_panels"]
    assert panels["nederlandse-loterijen"].require_admin
    assert panels["nederlandse-loterijen"].sidebar_title == "Nederlandse Loterijen"
    assert panels["mijn-loten"].require_admin
    assert panels["mijn-loten"].sidebar_title is None
    assert CARD_MODULE in hass.data[DATA_EXTRA_MODULE_URL].urls

    http = await aiohttp_client(hass.http.app)
    response = await http.get(CARD_URL)
    assert response.status == 200
    assert "class MijnLotenCard" in await response.text()

    private_url = "/api/mijn_loten/vrienden_personal"
    assert (await http.get(private_url)).status == 401
    read_only_headers = {"Authorization": f"Bearer {hass_read_only_access_token}"}
    assert (await http.get(private_url, headers=read_only_headers)).status == 403
    assert (await http.post(private_url, json={"action": "disable"}, headers=read_only_headers)).status == 403

    module = await http.get("/mijn_loten_static/screenshot-ocr.mjs")
    assert module.status == 200 and module.content_type in ("text/javascript", "application/javascript")
    assert "readScreenshot" in await module.text()
    worker = await http.get("/mijn_loten_static/ocr/worker.min.js")
    assert worker.status == 200
    await worker.read()

    fake_notify = AsyncMock()
    second_notify = AsyncMock(side_effect=RuntimeError("App tijdelijk offline"))
    hass.services.async_register(Platform.NOTIFY, "mobile_app_test", fake_notify)
    hass.services.async_register(Platform.NOTIFY, "mobile_app_tablet", second_notify)
    reader = await hass_ws_client(hass, hass_read_only_access_token)
    await reader.send_json_auto_id({"type": "mijn_loten/state"})
    assert (await reader.receive_json())["error"]["code"] == "unauthorized"
    client = await hass_ws_client(hass)

    async def command(kind, **fields):
        await client.send_json_auto_id({"type": f"mijn_loten/{kind}", **fields})
        answer = await client.receive_json()
        assert answer["success"], answer
        return answer["result"]

    await reader.send_json_auto_id({"type": "mijn_loten/visibility", "products": ["eurojackpot"]})
    assert (await reader.receive_json())["error"]["code"] == "unauthorized"
    tracker = entry.runtime_data
    with patch.object(tracker.store, "async_load", AsyncMock(return_value={
        "tickets": {}, "settings": {"target": "mobile_app_test", "mode": "all"},
        "outbox": {"old": {"title": "Trekkingsuitslag", "message": "Een eerdere uitslag"}},
    })):
        await tracker.load()
    assert (await command("state"))["settings"]["targets"] == ["mobile_app_test"]
    assert tracker.data["outbox"]["old"]["pending_targets"] == ["mobile_app_test"]
    await command("settings", targets=["mobile_app_test"], mode="off")
    assert not tracker.data["outbox"]
    legacy = await command("settings", target="mobile_app_test", mode="all", overlay=True, sound=False)
    assert legacy["settings"]["targets"] == ["mobile_app_test"]
    initial = await command("visibility", products=["eurojackpot"])
    assert initial["visibility_supported"]
    assert initial["settings"]["visible_products"] == ["eurojackpot"]
    configured = await command("settings", targets=["mobile_app_test", "mobile_app_tablet", "mobile_app_test"], mode="all")
    assert configured["settings"]["targets"] == ["mobile_app_test", "mobile_app_tablet"]
    assert configured["settings"]["visible_products"] == ["eurojackpot"]
    subscriber = await hass_ws_client(hass)
    await subscriber.send_json_auto_id({"type": "mijn_loten/celebrations"})
    subscription = await subscriber.receive_json()
    assert subscription["success"]
    await reader.send_json_auto_id({"type": "mijn_loten/celebrations"})
    assert (await reader.receive_json())["error"]["code"] == "unauthorized"
    first = (
        '<select id="drawcodeselector"><option value="P_MT_P202610">Oktober</option></select>'
    )
    second = first.replace("202610", "202611")
    none = {"prizeCount": 0, "wonPrizes": [], "enrichedData": []}
    prize = {
        "prizeCount": 1, "wonPrizes": [{"description": "Paraplu", "hasWon": True}],
        "enrichedData": [{"prizeTitle": "Paraplu"}],
    }
    @asynccontextmanager
    async def fetch(url, **kwargs):
        payload = prize if "/P_MT_P202611/" in url or "/P_MT_P202601/" in url else none
        yield SimpleNamespace(status=200, json=AsyncMock(return_value=payload))

    page = AsyncMock(return_value=first)
    with patch.object(tracker, "_get_page", page), patch.object(tracker.session, "post", fetch):
        await command("add", product="postcode", number="1234 ab")
        await tracker.refresh()
        assert fake_notify.await_count == 0
        assert (await command("state"))["tickets"][0]["number"] == "1234AB"
        tracker.last_attempt = tracker.last_postcode_poll = None
        page.return_value = second
        data = await command("refresh")
        ticket = data["tickets"][0]
        assert ticket["result"]["details"] == ["Paraplu"]
        assert ticket["history"]["P_MT_P202610"]["status"] == "none"
        assert fake_notify.await_count == 1
        assert second_notify.await_count == 1
        assert tracker.data["outbox"]["postcode-P_MT_P202611"]["pending_targets"] == ["mobile_app_tablet"]
        notification = fake_notify.await_args.args[0].data
        expected = "/nederlandse-loterijen?trekking=postcode-P_MT_P202611"
        assert notification["data"]["url"] == expected
        assert notification["data"]["clickAction"] == expected
        celebration = await subscriber.receive_json()
        assert celebration["id"] == subscription["id"]
        assert celebration["event"] == {
            "id": "postcode-P_MT_P202611", "product": "postcode", "draw": "November 2026",
            "detail": "Paraplu", "overlay": True, "sound": False, "url": expected,
        }
        second_notify.side_effect = None
        await tracker.refresh()
        assert fake_notify.await_count == 1
        assert second_notify.await_count == 2
        assert second_notify.await_args.args[0].data == fake_notify.await_args.args[0].data
        assert not tracker.data["outbox"]
        tracker.last_attempt = tracker.last_postcode_poll = None
        page.return_value = second.replace("202611", "202612")
        assert (await command("refresh"))["tickets"][0]["result"]["status"] == "none"
        assert fake_notify.await_count == 2
        assert second_notify.await_count == 3
        assert "Geen openbare postcodeprijs" in fake_notify.await_args.args[0].data["message"]
        await command("add", product="postcode", number="1234AB", draw_kind="fourteenth")
        await tracker.refresh()
        annual = next(
            row for row in (await command("state"))["tickets"] if row["draw_kind"] == "fourteenth"
        )
        assert annual["result"]["status"] == "waiting"
        tracker.last_attempt = tracker.last_postcode_poll = None
        page.return_value = page.return_value.replace("</select>", '<option value="P_ET_P202614">14e trekking</option></select>')
        new_data = await command("refresh")
        assert next(row for row in new_data["tickets"] if row["id"] == annual["id"])["result"]["period"] == "P_ET_P202614"
        assert fake_notify.await_args.args[0].data["data"]["url"] == "/nederlandse-loterijen?trekking=postcode-P_ET_P202614"
        combined = await command(
            "postcode_draws", number="1234 AB", name="Thuis",
            draw_kinds=["monthly", "thirteenth", "fourteenth", "bonus"], replace=True,
        )
        assert {item["number"] for item in combined["tickets"]} == {"1234AB"}
        assert {item["draw_kind"] for item in combined["tickets"]} == {
            "monthly", "thirteenth", "fourteenth", "bonus",
        }
        assert all(item["name"] == "Thuis" for item in combined["tickets"])
        updated = await command("postcode_draws", number="1234AB", draw_kinds=["monthly"], replace=True)
        assert [item["draw_kind"] for item in updated["tickets"] if item["active"]] == ["monthly"]
        inactive = next(item for item in updated["tickets"] if item["id"] == annual["id"])
        assert "P_ET_P202614" in inactive["history"]

        merged = await command("postcode_draws", number="1234AB", draw_kinds=["bonus"])
        assert {item["draw_kind"] for item in merged["tickets"] if item["active"]} == {"monthly", "bonus"}
        notification_count = fake_notify.await_count
        page.return_value = page.return_value.replace("</select>", """
          <option value="P_MT_P202601">Januari</option>
          <option value="P_MT_P202602">Februari</option>
          <option value="P_ET_P202613">13e trekking</option>
        </select>""")
        tracker.last_attempt = None
        archive = (await command("refresh"))["postcode_archive"]
        rows = {draw["code"]: draw for draw in archive["draws"]}
        assert rows["P_MT_P202601"]["date"] == "2026-01-31"
        assert rows["P_ET_P202613"]["date"] == "2026-06-30"
        assert archive["results"]["1234AB"]["P_MT_P202601"]["details"] == ["Paraplu"]
        assert archive["results"]["1234AB"]["P_MT_P202602"]["status"] == "none"
        assert archive["results"]["1234AB"]["P_ET_P202613"]["status"] == "none"
        assert fake_notify.await_count == notification_count
        for item in merged["tickets"]:
            await command("remove", ticket_id=item["id"])
        assert "1234AB" not in (await command("state"))["postcode_archive"]["results"]
        assert not (await command("state"))["tickets"]

    for kind, count, day, expected in (
        ("straatje", 10, "2026-11-10", "ONE_FIFTH"),
        ("straat", 10, "2026-11-10", "whole"),
        ("boulevardje", 100, "2026-12-31", "HALF"),
        ("boulevard", 100, "2026-12-31", "whole"),
    ):
        with patch.object(tracker, "_staats", AsyncMock(return_value=[])):
            nums = [f"AB {index:05d}" for index in range(count)]
            state = await command("add", product="staats", lot_type=kind, draw_date=day, numbers=nums, xl=True)
            bundle, = state["tickets"]
            assert len(bundle["numbers"]) == count
            assert bundle["fraction"] == expected
            assert bundle["xl"] is True
            await command("remove", ticket_id=bundle["id"])
    euro_fields = {"product": "eurojackpot", "euro_numbers": [11, 33, 38, 42, 47], "euro_bonus": [10, 11]}
    for day in ("2026-11-06", "2026-12-07"):
        await client.send_json_auto_id({"type": "mijn_loten/add", **euro_fields, "draw_date": day})
        assert (await client.receive_json())["error"]["code"] == "invalid_ticket"
    with patch.object(tracker, "_get_page", AsyncMock(return_value=eurojackpot_page("2026-11-10"))) as fetch:
        await command("add", draw_date="2026-11-10", **euro_fields)
        await hass.async_block_till_done()
        state = await command("state")
        euro, = state["tickets"]
        assert "eurojackpot" in state["products"]
        assert euro["result"]["status"] == "won"
        assert euro["result"]["url"] == f"{EUROJACKPOT_URL}?date=2026-11-10"
        assert fetch.await_count == 1
        await command("add", draw_date="2026-12-08", **euro_fields)
        await hass.async_block_till_done()
        assert fetch.await_count == 1
    with patch.object(tracker, "_get_page", AsyncMock(return_value=eurojackpot_page("2026-12-04"))):
        await command(
            "add", product="eurojackpot", euro_dates=["2026-12-04", "2026-12-11"],
            euro_lines=[
                *[{"euro_numbers": [1, 2, 3, 4, 5], "euro_bonus": [7, 9]} for _ in range(100)],
                {"euro_numbers": [11, 33, 38, 42, 47], "euro_bonus": [10, 11]},
            ],
        )
        await hass.async_block_till_done()
        euro = next(ticket for ticket in (await command("state"))["tickets"] if ticket["draw_date"] == "2026-12-04")
        assert euro["result"]["details"][0] == "Prijs op 1 van 101 speelrijen"
        assert len(euro["euro_lines"]) == 101
    with patch.object(tracker, "_poule_result", AsyncMock(return_value=parse_euro_poule(
        poule_payload("CLOSED_FOR_SALES", None),
    ))):
        state = await command("add", product="eurojackpot", euro_kind="poule", number="001234")
        poule = next(ticket for ticket in state["tickets"] if ticket.get("euro_kind") == "poule")
        assert poule["number"] == "001234"
        assert poule["draw_date"] == "2026-12-08"
        assert poule["result"]["status"] == "waiting"
        await hass.async_block_till_done()
    codes = [f"{i:06d}" for i in range(2000, 2031)]
    with patch.object(tracker, "_poule_result", AsyncMock(return_value=parse_euro_poule(
        poule_payload("CLOSED_FOR_SALES", None),
    ))) as lookup:
        batch = await command("add", product="eurojackpot", euro_kind="poule", euro_poule_codes=codes)
        assert {ticket["number"] for ticket in batch["tickets"] if ticket.get("euro_kind") == "poule"} == {
            "001234", *codes,
        }
        await command("add", product="eurojackpot", euro_kind="poule", euro_poule_codes=codes)
        await hass.async_block_till_done()
        assert lookup.await_count == len(codes)
    with patch.object(tracker, "_poule_result", AsyncMock(side_effect=[
        parse_euro_poule(poule_payload("CLOSED_FOR_SALES", None)), ValueError("Niet gevonden"),
    ])):
        await client.send_json_auto_id({
            "type": "mijn_loten/add", "product": "eurojackpot", "euro_kind": "poule",
            "euro_poule_codes": ["001239", "001240"],
        })
        assert "Nummer 2" in (await client.receive_json())["error"]["message"]
        assert not any(ticket["number"] == "001239" for ticket in (await command("state"))["tickets"])
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert "nederlandse-loterijen" not in hass.data["frontend_panels"]
    assert "mijn-loten" not in hass.data["frontend_panels"]
    assert CARD_MODULE not in hass.data[DATA_EXTRA_MODULE_URL].urls
    hass.config_entries.async_update_entry(entry, title="Mijn Loten")
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert entry.title == "Nederlandse Loterijen"
