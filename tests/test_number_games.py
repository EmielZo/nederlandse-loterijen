"""Regression cases for each new game and recurring ticket notifications."""

from datetime import date, datetime
from html import escape
import json
from unittest.mock import AsyncMock

import pytest

from custom_components.mijn_loten.number_games import (
    LottoDraw, draw_days, match_lotto, match_lucky_day, match_million, parse_lotto,
    parse_lucky_day, parse_million, prepare_ticket,
)
from custom_components.mijn_loten.results import SourceFormatError
from custom_components.mijn_loten.runtime import LotteryTracker

TODAY = date(2026, 12, 8)
NOW = datetime.fromisoformat("2026-12-08T22:00:00+01:00")
LUCKY_DAY = "2026-12-08"
MILLION_DAY = "2026-12-05"
SUPER_SATURDAY = "2026-11-28"


def test_number_games_can_be_saved_for_the_end_of_next_year():
    cases = {
        "lotto": {"draw_date": "2027-12-25", "game_lines": [{"numbers": [1, 2, 3, 4, 5, 6], "lotto_draw": "second"}]},
        "luckyday": {"draw_date": "2027-12-31", "game_lines": [{"numbers": [1, 2]}]},
        "miljoenenspel": {"draw_date": "2027-12-25", "numbers": ["01234A"]},
    }
    for product, data in cases.items():
        assert prepare_ticket(product, data, TODAY)["draw_date"] == data["draw_date"]
    assert LotteryTracker._euro_line_entries(None, {
        "euro_numbers": [1, 2, 3, 4, 5], "euro_bonus": [1, 2], "draw_date": "2027-12-31",
    }, TODAY)[0]["draw_date"] == "2027-12-31"


def nuxt(value):
    nodes = []

    def store(item):
        index = len(nodes)
        nodes.append(None)
        if isinstance(item, dict):
            item = {key: store(child) for key, child in item.items()}
        if isinstance(item, list):
            item = [store(child) for child in item]
        nodes[index] = item
        return index

    store(value)
    marker = nodes.index("DrawResultItemViewModel")
    for node in nodes:
        if isinstance(node, dict) and "_type" in node:
            node["_type"] = marker
    return '<script data-nuxt-data="nuxt-app">' + json.dumps(nodes) + "</script>"


def test_lotto_super_saturday_xl_and_45():
    rows = [{
        "_type": "DrawResultItemViewModel", "draw": {"drawDate": SUPER_SATURDAY}, "isXlDraw": index % 2 == 1,
        "winningNumbers": {"numbers": numbers, "bonusNumber": 13}, "jackpotGuaranteed": index == 2,
    } for index, numbers in enumerate(([1, 2, 3, 4, 5, 6], [1, 2, 8, 9, 10, 11],
                                       [2, 3, 4, 5, 6, 7], [1, 2, 4, 5, 8, 9]))]
    draws = parse_lotto(nuxt(rows), SUPER_SATURDAY)
    with pytest.raises(SourceFormatError):
        parse_lotto(nuxt(rows[:2]), SUPER_SATURDAY)
    with pytest.raises(SourceFormatError):
        parse_lotto(nuxt(rows), MILLION_DAY)
    entry = prepare_ticket("lotto", {"draw_date": SUPER_SATURDAY, "game_lines": [
        {"numbers": [1, 2, 20, 21, 22, 23], "xl": True, "lotto_draw": "first"},
        {"numbers": [2, 3, 4, 30, 31], "variant": "five", "lotto_draw": "second", "stake": 300},
        {"numbers": [2, 3, 4, 30], "variant": "four", "lotto_draw": "second", "stake": 150},
    ]}, TODAY)
    result = match_lotto(draws, entry, SUPER_SATURDAY)
    assert result["prize_cents"] == 13600
    assert result["free_lots"] == 1
    assert not result["prize_pending"]
    assert sum("tweede trekking" in item for item in result["details"]) == 2
    jackpot = match_lotto([LottoDraw((1, 2, 3, 4, 5, 6), 13, False, False)], {
        "game_lines": [{"numbers": [1, 2, 3, 4, 5, 6], "xl": False, "lotto_draw": "first"}],
    }, MILLION_DAY)
    assert jackpot["status"] == "won" and jackpot["prize_pending"] and jackpot["prize_cents"] == 0


def lucky_page(status="PUBLISHED"):
    data = {"result": {"numbers": list(range(1, 21)), "bonusFactor": 5},
            "drawDateTime": f"{LUCKY_DAY}T18:04:00+01:00", "drawId": "20261208LDY", "drawStatus": status}
    return f'<draw-result :selected-draw-result="{escape(json.dumps(data), quote=True)}"></draw-result>'


def test_lucky_day_bonus_free_lots_zero_hits_and_valid_stake():
    draw = parse_lucky_day(lucky_page(), LUCKY_DAY)
    with pytest.raises(SourceFormatError):
        parse_lucky_day(lucky_page("CLOSED_FOR_SALES"), LUCKY_DAY)
    with pytest.raises(SourceFormatError):
        parse_lucky_day(lucky_page(), MILLION_DAY)
    entry = prepare_ticket("luckyday", {"draw_date": LUCKY_DAY, "game_lines": [
        {"numbers": [1, 21], "bonus": True, "stake": 450},
        {"numbers": list(range(21, 31)), "stake": 2250},
        {"numbers": [2], "bonus": True, "stake": 300},
    ]}, TODAY)
    result = match_lucky_day(draw, entry, LUCKY_DAY)
    assert result["prize_cents"] == 7500 and result["free_lots"] == 5
    with pytest.raises(ValueError):
        prepare_ticket("luckyday", {"draw_date": LUCKY_DAY, "game_lines": [
            {"numbers": [2], "bonus": True, "stake": 600},
        ]}, TODAY)


def test_miljoenenspel_preserves_leading_zero_and_checks_letter_prizes():
    body = {"_type": "DrawResultsResponseViewModel",
            "draw": {"drawId": "20261205MJS", "drawDate": f"{MILLION_DAY}T17:05:00+01:00"},
            "mainPrize": {"winningTicketNumber": "01234 A", "winnings": 100000000},
            "secondaryPrizes": [{"winningLetter": letter, "winnings": cents}
                                for letter, cents in (("X", 200), ("Y", 200), ("Z", 100))]}
    draw = parse_million(json.dumps(body), MILLION_DAY)
    with pytest.raises(SourceFormatError):
        parse_million(json.dumps(body), SUPER_SATURDAY)
    entry = prepare_ticket("miljoenenspel", {"draw_date": MILLION_DAY, "numbers": ["01234 a", "01235Y", "01236Z", "01237C"]}, TODAY)
    result = match_million(draw, entry, MILLION_DAY)
    assert result["prize_cents"] == 100000300
    assert any("01234 A" in item and "Hoofdprijs" in item for item in result["details"])


async def test_recurring_lucky_day_fetches_each_draw_once_and_links_notifications(hass):
    tracker = LotteryTracker(hass, None)
    tracker.data = {"tickets": {}, "settings": {"mode": "all", "targets": ["mobile_app_test"], "overlay": True}, "outbox": {}}
    entry = {"product": "luckyday", "added": LUCKY_DAY, **prepare_ticket("luckyday", {
        "draw_date": "2026-12-01", "play_mode": "subscription", "weekdays": [1, 4],
        "game_lines": [{"numbers": [1], "stake": 150}],
    }, TODAY)}
    assert list(draw_days(entry, NOW)) == [LUCKY_DAY, "2026-12-04", "2026-12-01"]
    assert LUCKY_DAY not in list(draw_days(entry, NOW.replace(hour=18)))
    second = {**entry}
    tracker._number_draw = AsyncMock(return_value=(frozenset(range(1, 21)), 3))
    changes = await tracker._number_game("luckyday", [entry, second], NOW, False)
    assert tracker._number_draw.await_count == 3
    celebrations = tracker._apply("luckyday", changes, NOW)
    assert len(celebrations) == 1 and celebrations[0]["url"] == f"/nederlandse-loterijen?trekking=luckyday-{LUCKY_DAY}"
    assert set(tracker.data["outbox"]) == {f"luckyday-{LUCKY_DAY}"}
    assert entry["result"]["period"] == LUCKY_DAY and len(entry["history"]) == 3
    assert await tracker._number_game("luckyday", [entry], NOW, False) == []
