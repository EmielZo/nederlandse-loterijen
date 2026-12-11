from datetime import date, datetime
from unittest.mock import AsyncMock
from zoneinfo import ZoneInfo

import pytest

from custom_components.mijn_loten import vrienden
from custom_components.mijn_loten.runtime import LotteryTracker

TODAY = date(2026, 12, 11)
NOW = datetime(2026, 12, 11, 11, 10, tzinfo=ZoneInfo("Europe/Amsterdam"))


def table(rows):
    return "<table>" + "".join(
        "<tr>" + "".join(f"<td>{value}</td>" for value in row) + "</tr>" for row in rows
    ) + "</table>"


def test_vrienden_sources():
    hour = table([("00123-AB", "11-12-2026 11:00:00")])
    day = table([("00123-AB", "Geldprijs € 10.000,-", "11 december 2026"),
                 ("00123-AB", "Geldprijs € 100.000,-", "11 december 2026")])
    [(_, result)] = vrienden.parse_hourly(hour)
    assert result["period"] == "2026-12-11-uurprijs-1100"
    assert result["amount"] == 100000
    daily = vrienden.parse_daily(day, TODAY)
    assert [entry["amount"] for _, entry in daily] == [1000000, 10000000]
    assert len({entry["period"] for _, entry in daily}) == 2
    card = """
      <div class="daily-prizes-day js--daily-prizes-day">
        <div class="item"><time><text>6</text><text>ZO</text><text>DEC</text></time>
          <img alt="Geldprijs € 10.000,-"><span class="vllotnumber"><span>00123-AB</span></span>
        </div>
        <div class="item"><img alt="Geldprijs € 100.000,-"><span class="vllotnumber"><span>00123-CD</span></span></div>
      </div>
    """
    assert [(number, result["period"]) for number, result in vrienden.parse_daily(card, TODAY)] == [
        ("00123-AB", "2026-12-06-dagprijs"), ("00123-CD", "2026-12-06-weekprijs"),
    ]
    [extra] = vrienden.parse_extra_draws(table([("Kersttrekking 2026", "30 november 2026", "24 december 2026")]), TODAY)
    assert extra["draw"] == "2026-11-30"
    assert extra["publication"] == "2026-12-24"
    with pytest.raises(ValueError):
        vrienden.parse_hourly("<p>Service tijdelijk niet beschikbaar</p>")


def test_bingo_uses_the_week_and_ball_that_completes_the_card():
    last_ball = 24
    rows = [(f"{n}e getrokken bal:", n, "Bingo! U wint € 350" if n == last_ball else "Geen Bingo")
            for n in range(1, 37)]
    draws = vrienden.parse_bingo("<h2>VriendenLoterij Eredivisie Bingo uitslagen 7 december</h2>" + table(rows), TODAY)
    assert set(draws) == {"2026-12-07"}
    [ticket] = vrienden.prepare_tickets({"vrienden_kind": "bingo", "draw_date": "2026-12-07",
                                         "vrienden_bingo": [*range(1, 15), last_ball]}, TODAY)
    assert vrienden.match_bingo(ticket, draws["2026-12-07"], vrienden.BINGO)["amount"] == 35000
    ticket["vrienden_bingo"] = [*range(1, 15), 45]
    assert vrienden.match_bingo(ticket, draws["2026-12-07"], vrienden.BINGO)["status"] == "none"
    ticket["vrienden_bingo"] = [*range(1, 15), 20]
    assert vrienden.match_bingo(ticket, draws["2026-12-07"], vrienden.BINGO)["status"] == "review"
    with pytest.raises(ValueError):
        vrienden.parse_bingo("<h2>VriendenLoterij Eredivisie Bingo 7 december</h2>" + table(rows[:-1]), TODAY)


@pytest.mark.freeze_time("2026-12-11T11:10:00+01:00")
async def test_batch_and_clickable_hour_prize_keep_existing_storage(hass):
    tracker = LotteryTracker(hass, None)
    tracker.store = AsyncMock()
    tracker.store.async_load.return_value = {
        "tickets": {"existing": {"product": "staats", "history": {"old": {"status": "won"}}}},
        "settings": {"mode": "all", "targets": ["mobile_app_test"], "overlay": True},
        "outbox": {},
    }
    await tracker.load()
    await tracker.add({"product": "vrienden", "numbers": ["00123 ab", "00999-CD"],
                       "vrienden_extras": ["kerst"]})
    lots = [ticket for ticket in tracker.data["tickets"].values() if ticket["product"] == "vrienden"]
    assert [ticket["number"] for ticket in lots] == ["00123-AB", "00999-CD"]
    archive_path = "/uitslagen/informatie/dagelijkse-bekendmaking/archief/winnende-lotnummers-oktober"
    archive_url = vrienden.HOME + archive_path
    pages = {
        vrienden.HOURLY: table([("00123-AB", "11-12-2026 11:00:00")]),
        vrienden.RESULTS: table([("99999-AA", "Geldprijs € 10.000,-", "11 december 2026")]) +
        f'<a href="{archive_path}">Oktober</a><a href="https://voorbeeld.nl{archive_path}">Onbekend</a>',
        archive_url: table([("00123-AB", "Geldprijs € 100.000,-", "8 november 2026")]),
        vrienden.SCHEDULE: table([("Kersttrekking 2026", "30 november 2026", "24 december 2026")]),
    }

    async def get_page(url):
        return pages[url]

    tracker._get_page = AsyncMock(side_effect=get_page)
    changes = await tracker._vrienden(lots, NOW, False)
    [celebration] = tracker._apply("vrienden", changes, NOW)
    assert celebration["url"] == "/nederlandse-loterijen?trekking=vrienden-2026-12-11-uurprijs-1100"
    assert tracker.data["outbox"]["vrienden-2026-12-11-uurprijs-1100"]["pending_targets"] == ["mobile_app_test"]
    assert tracker.data["tickets"]["existing"]["history"]["old"]["status"] == "won"
    assert lots[1]["result"]["status"] == "waiting"
    assert lots[0]["history"]["2026-11-08-weekprijs"]["url"] == archive_url
    assert lots[0]["result"]["period"] == "2026-12-11-uurprijs-1100"
    assert len(tracker.data["outbox"]) == 1
    assert lots[0]["vrienden_calendar"][0]["publication"] == "2026-12-24"
    assert not tracker._apply("vrienden", await tracker._vrienden(lots, NOW, False), NOW)
    assert tracker._get_page.await_count == 4
    with pytest.raises(ValueError):
        await tracker.add({"product": "vrienden", "numbers": ["12345-AB", "00123-AB"]})
    assert len(tracker.data["tickets"]) == 3


def test_personal_form_parses_public_draws_and_only_keeps_prize_details():
    from custom_components.mijn_loten import vrienden_personal as personal

    iban = "NL13TEST0123456789"
    assert personal.normalize_iban("nl13 test 0123 4567 89") == iban
    with pytest.raises(ValueError):
        personal.normalize_iban("NL00TEST1234567890")
    code = "V_MT_V202611"
    draws = personal.published_draws(
        f'<select id="drawcodeselector"><option value="{code}">Uitslagen november 2026</option>'
        '<option value="other">Niet ondersteund</option></select>'
    )
    assert list(draws) == [code]
    result = personal.match_personal({
        "prizeCount": 2, "wonPrizes": [
            {"hasWon": True, "key": iban, "description": "€ 10,00"},
            {"hasWon": True, "description": "Prijs voor NL13 TEST 0123 4567 89"},
        ],
    }, code, draws[code])
    assert result["details"] == ["€ 10,00"]
    assert result["prize_count"] == 2 and result["draw_month"] == "2026-11-01"
    assert iban not in str(result) and "0123" not in str(result)
    with pytest.raises(ValueError):
        personal.match_personal({"prizeCount": 2, "wonPrizes": []}, code, draws[code])


@pytest.mark.freeze_time("2026-12-11T11:10:00+01:00")
async def test_personal_check_notifies_once_per_draw_and_polls_only_new_draws(hass):
    from custom_components.mijn_loten import vrienden_personal as personal

    tracker = LotteryTracker(hass, None)
    tracker.store = AsyncMock()
    tracker.vrienden_iban_store = AsyncMock()
    tracker.store.async_load.return_value = {
        "tickets": {}, "settings": {"mode": "wins", "targets": ["mobile_app_test"], "overlay": True},
        "outbox": {},
    }
    tracker.vrienden_iban_store.async_load.return_value = None
    await tracker.load()
    posted = []
    code = "V_MT_V202611"
    later = "V_ET_V202615"
    iban = "NL13TEST0123456789"
    tracker.vrienden_personal_draws = AsyncMock(return_value={
        "V_MT_V202610": "Oktober 2026", code: "November 2026",
        "V_ET_V202614": "Herfsttrekking 2026",
    })

    async def lookup(value, draw, label):
        posted.append(draw)
        assert value == iban
        return personal.match_personal({
            "prizeCount": 1, "wonPrizes": [{"hasWon": True, "description": "€ 10,00", "key": value}],
        }, draw, label)

    tracker._fetch_vrienden_personal = AsyncMock(side_effect=lookup)
    notify = AsyncMock()
    hass.services.async_register("notify", "mobile_app_test", notify)
    celebrations = []
    tracker.celebration_listeners.add(celebrations.append)
    # A new subscriber can start without choosing a draw.
    _, account = await tracker.check_vrienden_personal(None, iban)
    assert posted == [code]
    # Re-enabling an existing account neither rechecks its prize nor resets the baseline.
    assert await tracker.check_vrienden_personal(None, "", account) == (None, account)
    assert tracker.vrienden_personal_draws.await_count == 1
    await tracker.check_vrienden_personal(code, "", account)
    assert posted == [code, code]
    assert notify.await_count == 1
    assert len(celebrations) == 1
    assert celebrations[0]["url"].endswith("?trekking=vrienden-V_MT_V202611")
    assert iban not in str(tracker.snapshot()) and iban not in str(tracker.store.async_save.await_args)
    assert tracker.vrienden_iban_store.async_save.await_args.args[0]["accounts"][account]["iban"] == iban
    tracker.vrienden_personal_draws.return_value[later] = "Kersttrekking 2026"
    await tracker._poll_vrienden_personal(NOW)
    assert posted == [code, code, later]
    assert notify.await_count == 2
    await tracker.disable_vrienden_personal(account)
    assert not tracker.snapshot()["vrienden_personal_enabled"]
    assert code in tracker.snapshot()["tickets"][0]["history"]
    tracker.vrienden_iban_store.async_remove.assert_awaited_once()


@pytest.mark.freeze_time("2026-12-14T11:00:00+01:00")
async def test_vrienden_bingo_subscription_plays_new_rounds_as_card_matches(hass):
    tracker = LotteryTracker(hass, None)
    tracker.store = AsyncMock()
    tracker.store.async_load.return_value = {
        "tickets": {}, "settings": {"mode": "wins", "targets": ["mobile_app_test"], "overlay": True},
        "outbox": {},
    }
    await tracker.load()
    fields = {
        "product": "vrienden", "vrienden_kind": "bingo", "play_mode": "subscription",
        "draw_date": "2026-12-07", "vrienden_bingo": list(range(1, 16)),
    }
    await tracker.add(fields)
    with pytest.raises(ValueError):
        await tracker.add({**fields, "play_mode": "single", "draw_date": "2026-12-14"})
    ticket = next(iter(tracker.data["tickets"].values()))
    balls = [(n, "Bingo! U wint € 350" if n == 15 else "Geen Bingo") for n in range(1, 37)]
    tracker._vrienden_source = AsyncMock(return_value={"2026-12-07": balls, "2026-12-14": balls})
    now = datetime(2026, 12, 14, 11, tzinfo=ZoneInfo("Europe/Amsterdam"))
    changes = await tracker._vrienden([ticket], now, False)
    assert not tracker._apply("vrienden", changes, now)
    assert set(ticket["history"]) == {"2026-12-07", "2026-12-14"}
    assert ticket["result"]["status"] == "review"
    assert "Bingo-match" in tracker.data["outbox"]["vrienden-2026-12-14"]["message"]
    assert not await tracker._vrienden([ticket], now, False)


async def test_personal_legacy_migration_and_more_than_two_accounts(hass):
    from custom_components.mijn_loten import vrienden_personal as personal

    def fake_iban(index):
        bank = f"TEST{index:010d}"
        value = "".join(str(ord(char) - 55) if char.isalpha() else char for char in bank + "NL00")
        return f"NL{98 - int(value) % 97:02d}{bank}"

    code = "V_MT_V202611"
    later = "V_ET_V202615"
    initial = personal.match_personal({
        "prizeCount": 1, "wonPrizes": [{"hasWon": True, "description": "Boek naar keuze"}],
    }, code, "November 2026")
    tracker = LotteryTracker(hass, None)
    tracker.store = AsyncMock()
    tracker.vrienden_iban_store = AsyncMock()
    tracker.store.async_load.return_value = {
        "tickets": {}, "settings": {"mode": "wins", "targets": ["mobile_app_test"]}, "outbox": {},
        "vrienden_personal_result": {
            "id": "vrienden-personal", "product": "vrienden", "vrienden_kind": "personal",
            "name": "Persoonlijke uitslag", "result": initial, "history": {code: initial},
        },
    }
    tracker.vrienden_iban_store.async_load.return_value = {"iban": fake_iban(40), "known_draws": [code]}
    await tracker.load()
    assert tracker.vrienden_accounts() == [{"id": "vrienden-personal", "suffix": "0040"}]
    assert tracker.snapshot()["tickets"][0]["history"][code] == initial
    tracker.vrienden_personal_draws = AsyncMock(return_value={code: "November 2026"})
    notify = AsyncMock()
    hass.services.async_register("notify", "mobile_app_test", notify)

    async def lookup(iban, draw, label):
        return personal.match_personal({
            "prizeCount": 1, "wonPrizes": [{"hasWon": True, "description": "€ 10,00", "key": iban}],
        }, draw, label)

    tracker._fetch_vrienden_personal = AsyncMock(side_effect=lookup)
    _, second = await tracker.check_vrienden_personal(None, fake_iban(41))
    _, third = await tracker.check_vrienden_personal(None, fake_iban(42))
    assert len(tracker.vrienden_accounts()) == 3
    assert notify.await_count == 0
    with pytest.raises(ValueError, match="al opgeslagen"):
        await tracker.check_vrienden_personal(None, fake_iban(42))
    _, replacement = await tracker.check_vrienden_personal(None, fake_iban(43), second)
    assert replacement != second
    assert {row["suffix"] for row in tracker.vrienden_accounts()} == {"0040", "0042", "0043"}
    assert not any(fake_iban(i) in str(tracker.snapshot()) for i in range(40, 44))
    assert len(tracker.snapshot()["tickets"]) == 4  # Includes the replaced account's history.

    tracker.vrienden_personal_draws.return_value[later] = "Kersttrekking 2026"
    before = tracker._fetch_vrienden_personal.await_count
    await tracker._poll_vrienden_personal(NOW)
    assert tracker._fetch_vrienden_personal.await_count == before + 3
    assert notify.await_count == 1
    assert notify.await_args.args[0].data["data"]["url"].endswith("?trekking=vrienden-V_ET_V202615")
    await tracker.disable_vrienden_personal(third)
    assert {row["suffix"] for row in tracker.vrienden_accounts()} == {"0040", "0043"}
    assert any(later in ticket["history"] for ticket in tracker.snapshot()["tickets"] if ticket["id"] == third)
