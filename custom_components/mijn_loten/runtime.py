"""Refresh saved tickets and deliver one notification for each draw."""

from asyncio import Lock, gather
from datetime import UTC, date, datetime, timedelta
import logging
import re
from uuid import uuid4
from zoneinfo import ZoneInfo

from aiohttp import ClientError, ClientTimeout
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import vrienden, vrienden_personal
from .number_games import (
    LOTTO_HOME, MILLION_API, NUMBER_GAMES, draw_days, match_lotto, match_lucky_day,
    match_million, million_draw_id, parse_lotto, parse_lotto_jackpot, parse_lucky_day,
    parse_million, prepare_ticket, result_url,
)
from .results import (
    POSTCODE_API, POSTCODE_DRAW_CODES, POSTCODE_HEADERS, POSTCODE_PATTERN, POSTCODE_URL,
    EUROJACKPOT_HOME, EUROJACKPOT_URL, EURO_POULE_API, EURO_POULE_URL, STAATS_GROUPS, STAATS_HOME, STAATS_URL, TICKET_PATTERN,
    automation_prizes, match_eurojackpot_lines, match_postcode, match_staats_entry, parse_euro_poule, parse_eurojackpot,
    parse_eurojackpot_jackpot, parse_staats,
    parse_staats_jackpot, postcode_draw_codes, postcode_draw_date, postcode_draw_label, postcode_waiting,
    SourceFormatError, valid_eurojackpot_numbers, waiting,
)


DOMAIN = "mijn_loten"
NAME = "Nederlandse Loterijen"
PANEL = "nederlandse-loterijen"
LEGACY_PANEL = "mijn-loten"
TIMEOUT = ClientTimeout(total=18)
NL = ZoneInfo("Europe/Amsterdam")
INTERVAL = timedelta(minutes=10)
EVENT_RESULT = f"{DOMAIN}_result"
SOURCES = {"staats": "Staatsloterij", "postcode": "Postcode Loterij", "eurojackpot": "Eurojackpot", **NUMBER_GAMES,
           "vrienden": "VriendenLoterij"}
JACKPOT_SOURCES = {
    "staats": (STAATS_HOME, parse_staats_jackpot),
    "eurojackpot": (EUROJACKPOT_HOME, parse_eurojackpot_jackpot),
    "lotto": (LOTTO_HOME, parse_lotto_jackpot),
}
_NUMBER_SOURCES = {
    "lotto": (parse_lotto, match_lotto),
    "luckyday": (parse_lucky_day, match_lucky_day),
    "miljoenenspel": (parse_million, match_million),
}
_NUMBER_BATCH = 8
_NUMBER_RETRY = timedelta(hours=2)
_EURO_WEEKDAYS = {1, 4}
_LOGGER = logging.getLogger(__name__)
_SOURCE_ERRORS = (ClientError, TimeoutError, ValueError)
_POULE_TOKEN = re.compile(r'window\.RequestVerificationToken\s*=\s*"([A-Za-z0-9_-]+)"')


class LotteryTracker:
    """Store private ticket information outside the HA state machine."""

    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry
        self.store = Store(hass, 1, DOMAIN, private=True)
        self.vrienden_iban_store = Store(hass, 1, vrienden_personal.STORE_KEY, private=True)
        self.vrienden_private = {}
        self.vrienden_personal_lock = Lock()
        self.vrienden_personal_poll = None
        self.session = async_get_clientsession(hass)
        self.lock = Lock()
        self.archive_lock = Lock()
        self.archive_errors = set()
        self.data = {}
        self.errors = {}
        self.last_checked = {}
        self.last_attempt = None
        self.last_postcode_poll = None
        self.vrienden_polls = {}
        self.vrienden_pages = {}
        self.vrienden_errors = set()
        self.last_jackpot_poll = {}
        self.jackpots = {}
        self.number_retry = {}
        self.celebration_listeners = set()
        self.update_listeners = set()
        self.result_events = []

    async def load(self):
        self.data = await self.store.async_load() or {"tickets": {}, "settings": {}, "outbox": {}}
        self.data.setdefault("postcode_archive", {"draws": {}, "results": {}})
        self.data.setdefault("vrienden_draws", [])
        stored_private = await self.vrienden_iban_store.async_load() or {}
        self.vrienden_private = stored_private.get("accounts", {})
        if "iban" in stored_private:
            self.vrienden_private = {"vrienden-personal": stored_private}
        personal_results = self.data.setdefault("vrienden_personal_results", {})
        if legacy := self.data.pop("vrienden_personal_result", None):
            personal_results.setdefault(legacy["id"], legacy)
        for account_id, row in self.vrienden_private.items():
            if account_id in personal_results:
                personal_results[account_id]["name"] = f"Persoonlijke uitslag · IBAN ••••{row['iban'][-4:]}"
        settings = self.data["settings"]
        legacy_target = settings.pop("target", "")
        targets = settings.setdefault("targets", [legacy_target] if legacy_target else [])
        for message in self.data["outbox"].values():
            message.setdefault("pending_targets", list(targets))

    def targets(self):
        return sorted(
            name for name in self.hass.services.async_services().get("notify", {})
            if name.startswith("mobile_app_")
        )

    def _postcode_draws_for_year(self, year):
        draws = self.data["postcode_archive"]["draws"]
        return [
            draw for code, draw in draws.items()
            if code[6:10] == year or (draw["date"] or "").startswith(year)
        ]

    def snapshot(self):
        now = dt_util.now(NL)
        year = str(now.year)
        archive = self.data["postcode_archive"]
        draws = self._postcode_draws_for_year(year)
        draws.sort(key=lambda draw: (draw["date"] or "", draw["code"]), reverse=True)
        tickets = list(self.data["tickets"].values())
        tickets.extend(self.data.get("vrienden_personal_results", {}).values())
        return {
            "tickets": tickets,
            "vrienden_personal_enabled": bool(self.vrienden_private),
            "vrienden_personal_error": self.errors.get("vrienden_personal", ""),
            "products": list(SOURCES),
            "visibility_supported": True,
            "vrienden_draws": self.data.get("vrienden_draws", []),
            "settings": self.data["settings"],
            "targets": self.targets(),
            "errors": {key: value for key, value in self.errors.items() if key != "vrienden_personal"},
            "last_checked": self.last_checked,
            "staats_jackpot": self.current_jackpot(now),
            "eurojackpot_jackpot": self.current_jackpot(now, "eurojackpot"),
            "lotto_jackpot": self.current_jackpot(now, "lotto"),
            "postcode_archive": {
                "year": year,
                "draws": draws,
                "results": archive["results"],
                "unavailable": {
                    number: [code for code in sorted(archive["draws"]) if (number, code) in self.archive_errors]
                    for number in archive["results"]
                },
            },
        }

    def _at_capacity(self, extra=1):
        tickets = self.data["tickets"].values()
        count = sum(item["product"] != "postcode" for item in tickets)
        return count + len({item["number"] for item in tickets if item["product"] == "postcode"}) + extra > 30

    async def set_postcode_draws(self, number, name, draw_kinds, *, replace):
        """Apply the checked draws as one change, retaining disabled draw history."""
        number = re.sub(r"\s+", "", number).upper()
        if not re.fullmatch(POSTCODE_PATTERN, number):
            raise ValueError("Gebruik vier cijfers en twee letters voor een postcode.")
        selected = set(draw_kinds)
        async with self.lock:
            tickets = self.data["tickets"]
            existing = {
                item.get("draw_kind", "monthly"): item for item in tickets.values()
                if item["product"] == "postcode" and item["number"] == number
            }
            if not selected and not (replace and existing):
                raise ValueError("Vink ten minste één trekking aan.")
            if not existing and self._at_capacity():
                raise ValueError("Er kunnen maximaal 30 postcodes en Staatslot-invoeren worden bijgehouden.")

            for draw_kind in POSTCODE_DRAW_CODES:
                ticket = existing.get(draw_kind)
                enabled = draw_kind in selected
                if ticket is not None:
                    if enabled and not ticket.get("active", True):
                        ticket["result"] = None
                    if replace or enabled:
                        ticket["active"] = enabled
                    if replace or name.strip():
                        ticket["name"] = name.strip()
                elif enabled:
                    ticket_id = uuid4().hex
                    tickets[ticket_id] = {
                        "id": ticket_id, "product": "postcode", "number": number,
                        "name": name.strip(), "added": dt_util.now(NL).date().isoformat(),
                        "draw_kind": draw_kind, "active": True, "result": None,
                    }
            await self.store.async_save(self.data)

    async def add(self, data):
        product = data["product"]
        number = re.sub(r"\s+", "", data.get("number", "")).upper()
        today = dt_util.now(NL).date()
        if product == "vrienden":
            entries = vrienden.prepare_tickets(data, today)
            async with self.lock:
                tickets = self.data["tickets"]
                existing = [
                    value for value in tickets.values() if value["product"] == product
                ]
                def overlaps(first, second):
                    if first["vrienden_kind"] != second["vrienden_kind"]:
                        return False
                    if first["vrienden_kind"] == "lot":
                        return first["number"] == second["number"]
                    if first["vrienden_bingo"] != second["vrienden_bingo"]:
                        return False
                    start, end = sorted((first, second), key=lambda row: (
                        row["draw_date"], row.get("play_mode", "single") != "subscription",
                    ))
                    return start["draw_date"] == end["draw_date"] or start.get("play_mode") == "subscription"

                if any(overlaps(existing_ticket, new_ticket) for existing_ticket in existing for new_ticket in entries):
                    raise ValueError("Dit lotnummer of deze Bingokaart staat al in het overzicht.")
                if self._at_capacity(len(entries)):
                    raise ValueError("Er kunnen maximaal 30 lotinvoeren en postcodes worden bijgehouden.")
                for fields in entries:
                    ticket_id = uuid4().hex
                    tickets[ticket_id] = {
                        "id": ticket_id, "product": product, "added": today.isoformat(),
                        "name": data.get("name", "").strip(), **fields,
                    }
                await self.store.async_save(self.data)
            return
        if product in NUMBER_GAMES:
            fields = prepare_ticket(product, data, today)
            async with self.lock:
                if self._at_capacity():
                    raise ValueError("Er kunnen maximaal 30 lotinvoeren en postcodes worden bijgehouden.")
                ticket_id = uuid4().hex
                self.data["tickets"][ticket_id] = {
                    "id": ticket_id, "product": product, "added": today.isoformat(),
                    "name": data.get("name", "").strip(), **fields,
                }
                await self.store.async_save(self.data)
            return
        if product == "eurojackpot":
            await self._add_eurojackpot(data, today)
            return
        if product == "staats":
            try:
                draw = date.fromisoformat(data.get("draw_date", ""))
            except ValueError as err:
                raise ValueError("Kies de trekkingsdatum die op het lot staat.") from err
            if not today.year - 3 <= draw.year <= today.year + 1:
                raise ValueError("Kies een recente of eerstvolgende trekkingsdatum.")
            kind = data.get("lot_type", "single")
            fraction = data.get("fraction", "whole")
            fields = {"draw_date": draw.isoformat(), "xl": data.get("xl", False)}
            if kind in STAATS_GROUPS:
                count = STAATS_GROUPS[kind]
                numbers = [re.sub(r"\s+", "", value).upper() for value in data.get("numbers", [])]
                if len(numbers) != count or len(set(numbers)) != count:
                    raise ValueError(f"Vul alle {count} verschillende lotnummers in.")
                width = 1 if count == 10 else 2
                if any(not re.fullmatch(TICKET_PATTERN, value) for value in numbers):
                    raise ValueError("Gebruik per lotnummer twee letters en vijf cijfers.")
                if len({value[-width:] for value in numbers}) != count:
                    raise ValueError("De nummers moeten samen alle eindcijfers van de bundel bevatten.")
                fraction = ("HALF" if (draw.month, draw.day) == (12, 31) else "ONE_FIFTH") if kind.endswith("je") else "whole"
                number = numbers[0]
                fields.update(numbers=numbers, lot_type=kind)
            elif not re.fullmatch(TICKET_PATTERN, number):
                raise ValueError("Gebruik twee letters en vijf cijfers voor een Staatslot.")
            fields.update(fraction=fraction, result=waiting(draw.isoformat()))
        else:
            if not re.fullmatch(POSTCODE_PATTERN, number):
                raise ValueError("Gebruik vier cijfers en twee letters voor een postcode.")
            fields = {"result": None, "draw_kind": data.get("draw_kind", "monthly")}

        async with self.lock:
            tickets = self.data["tickets"]
            known_postcode = product == "postcode" and any(
                item["product"] == "postcode" and item["number"] == number for item in tickets.values()
            )
            if self._at_capacity() and not known_postcode:
                raise ValueError("Er kunnen maximaal 30 invoeren worden bijgehouden. Een lotenbundel telt als één invoer.")
            for item in tickets.values():
                if item["product"] != product:
                    continue
                if product == "postcode":
                    duplicate = item["number"] == number and item.get("draw_kind", "monthly") == fields["draw_kind"]
                else:
                    same_draw = all(item[key] == fields[key] for key in ("draw_date", "fraction", "xl"))
                    duplicate = same_draw and set(item.get("numbers", [item["number"]])).intersection(
                        fields.get("numbers", [number])
                    )
                if duplicate:
                    raise ValueError("Dit lot of deze postcode voor deze trekking staat al in Nederlandse Loterijen.")
            ticket_id = uuid4().hex
            tickets[ticket_id] = {
                "id": ticket_id, "product": product, "number": number,
                "name": data.get("name", "").strip(), "added": today.isoformat(), **fields,
            }
            await self.store.async_save(self.data)

    @staticmethod
    def _euro_lines(ticket):
        return ticket["euro_lines"] if "euro_lines" in ticket else [{
            "euro_numbers": ticket["euro_numbers"], "euro_bonus": ticket["euro_bonus"],
        }]

    def _euro_line_entries(self, data, today):
        selections = data.get("euro_lines") or [{
            "euro_numbers": data.get("euro_numbers", []), "euro_bonus": data.get("euro_bonus", []),
        }]
        lines = []
        for line in selections:
            main, bonus = line["euro_numbers"], line["euro_bonus"]
            if not valid_eurojackpot_numbers(main, 5, 50) or not valid_eurojackpot_numbers(bonus, 2, 12):
                raise ValueError("Kies per speelrij vijf verschillende getallen van 1–50 en twee verschillende bonusgetallen van 1–12.")
            lines.append({"euro_numbers": sorted(main), "euro_bonus": sorted(bonus)})
        recurring = data.get("play_mode") == "subscription"
        weekdays = sorted(set(data.get("weekdays", []))) if recurring else []
        if recurring and (not weekdays or not _EURO_WEEKDAYS.issuperset(weekdays)):
            raise ValueError("Kies dinsdag, vrijdag of beide voor je doorlopende Eurojackpot-deelname.")
        values = [data.get("draw_date", "")] if recurring else data.get("euro_dates", [data.get("draw_date", "")])
        try:
            dates = [date.fromisoformat(day) for day in values]
        except ValueError as err:
            raise ValueError("Kies een Eurojackpot-trekking.") from err
        entries = []
        for draw in sorted(set(dates)):
            if draw.weekday() not in _EURO_WEEKDAYS or not today - timedelta(days=28) <= draw <= date(today.year + 1, 12, 31):
                raise ValueError("Kies dinsdag- of vrijdagtrekkingen uit de lijst.")
            if recurring and draw.weekday() not in weekdays:
                raise ValueError("Kies een eerste trekking op een van je vaste speeldagen.")
            iso = draw.isoformat()
            entry = {
                "euro_kind": "lines", "number": "", "draw_date": iso, "euro_lines": lines,
                "result": {**waiting(iso), "url": f"{EUROJACKPOT_URL}?date={iso}"},
            }
            if recurring:
                entry.update(play_mode="subscription", weekdays=weekdays, through=None)
            entries.append(entry)
        return entries

    @staticmethod
    def _overlapping_euro_draws(first, second):
        first_days = first.get("weekdays", [])
        second_days = second.get("weekdays", [])
        if first_days and second_days:
            return bool(set(first_days).intersection(second_days))
        if not (first_days or second_days):
            return first["draw_date"] == second["draw_date"]
        subscription, single = (first, second) if first_days else (second, first)
        single_date = single["draw_date"]
        return single_date >= subscription["draw_date"] and date.fromisoformat(single_date).weekday() in subscription["weekdays"]

    async def _add_eurojackpot(self, data, today):
        if data.get("euro_kind") == "poule":
            numbers = data.get("euro_poule_codes", [re.sub(r"\s+", "", data.get("number", ""))])
            entries = await self._poule_entries(list(dict.fromkeys(numbers)), today)
        else:
            entries = self._euro_line_entries(data, today)
        async with self.lock:
            tickets = self.data["tickets"]
            if data.get("euro_kind") == "poule":
                existing_numbers = self._saved_poule_codes()
                entries = [entry for entry in entries if entry["number"] not in existing_numbers]
            else:
                euro_tickets = [
                    ticket for ticket in tickets.values()
                    if ticket["product"] == "eurojackpot" and ticket.get("euro_kind", "lines") == "lines"
                ]
                if any(
                    self._euro_lines(existing) == entry["euro_lines"] and self._overlapping_euro_draws(existing, entry)
                    for entry in entries for existing in euro_tickets
                ):
                    raise ValueError("Dit Eurojackpot-lot staat al in Nederlandse Loterijen.")
            if not entries:
                return
            if self._at_capacity(len(entries)):
                raise ValueError("Er kunnen maximaal 30 lotinvoeren en postcodes worden bijgehouden.")
            for entry in entries:
                ticket_id = uuid4().hex
                tickets[ticket_id] = {
                    "id": ticket_id, "product": "eurojackpot", "added": today.isoformat(),
                    "name": data.get("name", "").strip(), **entry,
                }
            await self.store.async_save(self.data)

    def _saved_poule_codes(self):
        return {
            ticket["number"] for ticket in self.data["tickets"].values()
            if ticket["product"] == "eurojackpot" and ticket.get("euro_kind") == "poule"
        }

    async def _poule_entries(self, numbers, today):
        for index, number in enumerate(numbers, 1):
            if not re.fullmatch(r"[0-9]{1,20}", number) or not int(number):
                raise ValueError(f"Nummer {index} in je lijst is geen geldig Poulespel-nummer.")
        async with self.lock:
            existing = self._saved_poule_codes()
            pending = [(index, number) for index, number in enumerate(numbers, 1) if number not in existing]
            if self._at_capacity(len(pending)):
                raise ValueError("Er kunnen maximaal 30 lotinvoeren en postcodes worden bijgehouden.")
        entries = []
        for index, number in pending:
            try:
                result = await self._poule_result(number)
            except (ClientError, TimeoutError) as err:
                raise ValueError("De officiële Poulespel-zoeker is tijdelijk niet beschikbaar.") from err
            except ValueError as err:
                raise ValueError(f"Nummer {index} in je lijst: {err}") from err
            if date.fromisoformat(result["period"]) < today - timedelta(days=28):
                raise ValueError(f"De trekking voor nummer {index} is meer dan vier weken geleden.")
            entries.append({
                "euro_kind": "poule", "number": number, "draw_date": result["period"], "result": result,
            })
        return entries

    async def remove(self, ticket_id):
        async with self.lock:
            tickets = self.data["tickets"]
            removed = tickets.pop(ticket_id, None)
            if removed is None:
                raise ValueError("Dit lot staat niet meer in Nederlandse Loterijen.")
            if removed["product"] == "postcode":
                number = removed["number"]
                if not any(item["product"] == "postcode" and item["number"] == number for item in tickets.values()):
                    self.data["postcode_archive"]["results"].pop(number, None)
                    self.archive_errors = {key for key in self.archive_errors if key[0] != number}
            await self.store.async_save(self.data)

    async def configure(self, targets, mode, *, overlay=None, sound=None, products=None):
        targets = list(dict.fromkeys(targets))
        async with self.lock:
            settings = self.data["settings"]
            known_targets = set(self.targets()) | set(settings["targets"])
            if (mode != "off" and not targets) or not known_targets.issuperset(targets):
                raise ValueError("Vink minstens één geregistreerd apparaat aan voor pushmeldingen.")
            settings.update(targets=targets, mode=mode)
            if overlay is not None:
                settings["overlay"] = overlay
            if sound is not None:
                settings["sound"] = sound
            if products is not None:
                selected = set(products)
                settings["notify_products"] = [product for product in SOURCES if product in selected]
            if mode == "off":
                self.data["outbox"].clear()
            else:
                outbox = self.data["outbox"]
                for key, message in list(outbox.items()):
                    message["pending_targets"] = [
                        target for target in message["pending_targets"] if target in targets
                    ]
                    if not message["pending_targets"]:
                        del outbox[key]
            await self.store.async_save(self.data)

    async def set_visible_products(self, products):
        async with self.lock:
            selected = set(products)
            self.data["settings"]["visible_products"] = [product for product in SOURCES if product in selected]
            await self.store.async_save(self.data)

    async def _get_page(self, url, *, headers=None, missing_ok=False):
        async with self.session.get(url, headers=headers, timeout=TIMEOUT) as response:
            if missing_ok and response.status == 404:
                return None
            response.raise_for_status()
            return await response.text()

    def current_jackpot(self, now, product="staats"):
        jackpot = self.jackpots.get(product)
        if jackpot and now < datetime.fromisoformat(jackpot["expires_at"]):
            return jackpot
        return None

    async def _refresh_jackpot(self, now, product="staats"):
        interval = timedelta(hours=1) if self.current_jackpot(now, product) else INTERVAL
        last_poll = self.last_jackpot_poll.get(product)
        if last_poll is not None and now - last_poll < interval:
            return
        self.last_jackpot_poll[product] = now
        url, parse = JACKPOT_SOURCES[product]
        try:
            jackpot = parse(await self._get_page(url), now)
            if jackpot is not None:
                self.jackpots[product] = jackpot
        except _SOURCE_ERRORS:
            _LOGGER.debug("De actuele jackpotstand van %s kon niet worden opgehaald", SOURCES[product])

    async def _staats(self, tickets, now, force):
        pending = [
            ticket for ticket in tickets
            if ticket["draw_date"] <= now.date().isoformat()
            and (force or ticket["result"]["status"] == "waiting")
        ]
        if not pending:
            return []
        latest = parse_staats(await self._get_page(STAATS_URL))
        draws = {latest.date: latest}
        changes = []
        for ticket in pending:
            day = ticket["draw_date"]
            if day not in draws:
                page = await self._get_page(latest.archive_url(date.fromisoformat(day)), missing_ok=True)
                draws[day] = parse_staats(page) if page else None
            draw = draws[day]
            if draw is not None:
                changes.append((ticket, match_staats_entry(draw, ticket, now)))
        return changes

    async def _eurojackpot(self, tickets, now, force):
        latest = (now.date() if now.hour >= 22 else now.date() - timedelta(days=1)).isoformat()
        pending = {}
        subscriptions = {}
        changes = []
        failed = None
        for ticket in tickets:
            if ticket.get("play_mode") == "subscription":
                for day in draw_days(ticket, now):
                    previous = ticket.get("history", {}).get(day)
                    if previous and (not force or previous["status"] != "review"):
                        continue
                    retry_at = self.number_retry.get(("eurojackpot", day))
                    if force or retry_at is None or retry_at <= now:
                        subscriptions.setdefault(day, []).append(ticket)
                continue
            day = ticket["draw_date"]
            if day > latest or (not force and ticket["result"]["status"] != "waiting"):
                continue
            if ticket.get("euro_kind") != "poule":
                pending.setdefault(day, []).append(ticket)
                continue
            try:
                result = await self._poule_result(ticket["number"])
                if result["period"] == day:
                    changes.append((ticket, result))
            except _SOURCE_ERRORS as err:
                failed = err
        for day in sorted(subscriptions, reverse=True)[:_NUMBER_BATCH]:
            pending.setdefault(day, []).extend(subscriptions[day])
        for day, entries in pending.items():
            draw = None
            try:
                page = await self._get_page(f"{EUROJACKPOT_URL}?date={day}", missing_ok=True)
                draw = parse_eurojackpot(page, day) if page else None
            except _SOURCE_ERRORS as err:
                failed = err
            if draw is not None:
                self.number_retry.pop(("eurojackpot", day), None)
                changes.extend((ticket, match_eurojackpot_lines(draw, self._euro_lines(ticket))) for ticket in entries)
            elif day in subscriptions and day < now.date().isoformat():
                self.number_retry["eurojackpot", day] = now + _NUMBER_RETRY
        if failed and not changes:
            raise failed
        return changes

    async def _number_draw(self, product, day):
        parse, _ = _NUMBER_SOURCES[product]
        url = f"{MILLION_API}{million_draw_id(day)}" if product == "miljoenenspel" else result_url(product, day)
        page = await self._get_page(url, missing_ok=True)
        return parse(page, day) if page else None

    async def _number_game(self, product, tickets, now, force):
        _, match = _NUMBER_SOURCES[product]
        pending = {}
        # Force refresh checks unresolved payouts and the current result. The annual
        # backlog still advances even when a recent result can't be fetched.
        for ticket in tickets:
            for day in draw_days(ticket, now):
                previous = ticket.get("history", {}).get(day)
                if previous and (not force or (
                    previous["status"] != "review" and (ticket["result"]["period"] != day or not previous.get("prize_pending"))
                )):
                    continue
                retry_at = self.number_retry.get((product, day))
                if retry_at is None or retry_at <= now or force:
                    pending.setdefault(day, []).append(ticket)
        if not pending:
            return []
        changes = []
        failure = False
        for day in sorted(pending, reverse=True)[:_NUMBER_BATCH]:
            try:
                draw = await self._number_draw(product, day)
            except _SOURCE_ERRORS:
                draw = None
                failure = True
            if draw is None:
                if day < now.date().isoformat():
                    self.number_retry[product, day] = now + _NUMBER_RETRY
                continue
            self.number_retry.pop((product, day), None)
            changes.extend((ticket, match(draw, ticket, day)) for ticket in pending[day])
        if failure and not changes:
            raise ValueError("De openbare uitslag is tijdelijk niet beschikbaar.")
        return changes

    async def _poule_result(self, number):
        async with self.session.get(EURO_POULE_URL, timeout=TIMEOUT, allow_redirects=False) as response:
            response.raise_for_status()
            match = _POULE_TOKEN.search(await response.text())
            cookies = {name: cookie.value for name, cookie in response.cookies.items()}
        if not match:
            raise ValueError("De officiële Poulespel-zoeker is tijdelijk niet beschikbaar.")
        headers = {"Accept": "application/json", "RequestVerificationToken": match[1]}
        async with self.session.get(
            EURO_POULE_API, params={"wagerId": number}, headers=headers, cookies=cookies,
            timeout=TIMEOUT, allow_redirects=False,
        ) as response:
            if response.status == 400:
                error = await response.json(content_type=None)
                if error.get("errorCode") in ("PouleGameInvalidOrNotFoundError", "PouleGameProductOrderNotFoundInStatusError"):
                    raise ValueError("Dit Poulespel-nummer is niet gevonden. Controleer het nummer op je lot.")
            if response.status != 200:
                raise ValueError("De officiële Poulespel-zoeker is tijdelijk niet beschikbaar.")
            return parse_euro_poule(await response.json(content_type=None))

    async def _postcode(self, tickets, now, force):
        active = [ticket for ticket in tickets if ticket.get("active", True)]
        if (
            not force and self.last_postcode_poll
            and now - self.last_postcode_poll < timedelta(minutes=30)
            and all(ticket["result"] is not None for ticket in active)
        ):
            return []
        page = await self._get_page(POSTCODE_URL, headers=POSTCODE_HEADERS)
        published = postcode_draw_codes(page)
        archive = self.data["postcode_archive"]
        years = {str(now.year - 1), str(now.year)}
        archive["draws"] = {
            code: draw for code, draw in archive["draws"].items() if code[6:10] in years
        }
        for kind, codes in published.items():
            for code in codes:
                if code[6:10] in years:
                    archive["draws"][code] = {
                        "code": code, "label": postcode_draw_label(kind, code),
                        "date": postcode_draw_date(code),
                    }
        changes = []
        for ticket in active:
            draw_kind = ticket.get("draw_kind", "monthly")
            codes = published.get(draw_kind)
            code = codes[-1] if codes else None
            previous = ticket["result"]
            if code is None:
                if previous is None:
                    changes.append((ticket, postcode_waiting(draw_kind)))
                continue
            if previous and (previous["period"] > code or (not force and previous["period"] == code)):
                continue
            result = await self._postcode_result(ticket["number"], code)
            changes.append((ticket, result))
        self.last_postcode_poll = now
        return changes

    async def _postcode_result(self, number, code):
        url = f"{POSTCODE_API}/{code}/?resultSize=25"
        async with self.session.post(
            url, data={"query": number}, headers=POSTCODE_HEADERS, timeout=TIMEOUT,
            allow_redirects=False,
        ) as response:
            if response.status != 200:
                raise ValueError("Onverwachte status van de Postcode Loterij-uitslagzoeker")
            return match_postcode(await response.json(content_type=None), code)

    async def _archive_postcode(self, now):
        if self.archive_lock.locked():
            return
        async with self.archive_lock:
            async with self.lock:
                archive = self.data["postcode_archive"]
                changed = False
                for ticket in self.data["tickets"].values():
                    if ticket["product"] != "postcode":
                        continue
                    results = archive["results"].setdefault(ticket["number"], {})
                    for code, result in ticket.get("history", {}).items():
                        if code in archive["draws"]:
                            changed |= results.get(code) != result
                            results[code] = result
                            self.archive_errors.discard((ticket["number"], code))
                for results in archive["results"].values():
                    for code in results.keys() - archive["draws"].keys():
                        del results[code]
                        changed = True
                codes = [draw["code"] for draw in self._postcode_draws_for_year(str(now.year))]
                pending = [
                    (number, code) for number, results in archive["results"].items()
                    for code in codes if code not in results
                ]
                if changed:
                    await self.store.async_save(self.data)
            for start in range(0, len(pending), 3):
                batch = pending[start:start + 3]
                found = await gather(*(self._postcode_result(*key) for key in batch), return_exceptions=True)
                async with self.lock:
                    changed = False
                    for (number, code), result in zip(batch, found, strict=True):
                        if number not in archive["results"] or code not in archive["draws"]:
                            continue
                        if isinstance(result, _SOURCE_ERRORS):
                            self.archive_errors.add((number, code))
                        elif isinstance(result, BaseException):
                            raise result
                        else:
                            self.archive_errors.discard((number, code))
                            archive["results"][number].setdefault(code, result)
                            changed = True
                    if changed:
                        await self.store.async_save(self.data)

    async def vrienden_personal_draws(self):
        try:
            return vrienden_personal.published_draws(await self._get_page(vrienden.RESULTS))
        except _SOURCE_ERRORS:
            raise SourceFormatError("De trekkingen konden niet worden opgehaald.") from None

    def vrienden_accounts(self):
        return [
            {"id": account_id, "suffix": record["iban"][-4:]}
            for account_id, record in self.vrienden_private.items()
        ]

    async def disable_vrienden_personal(self, account_id):
        async with self.vrienden_personal_lock:
            if account_id not in self.vrienden_private:
                raise ValueError("Kies een opgeslagen IBAN.")
            updated = {key: value for key, value in self.vrienden_private.items() if key != account_id}
            if updated:
                await self.vrienden_iban_store.async_save({"accounts": updated})
            else:
                await self.vrienden_iban_store.async_remove()
            self.vrienden_private = updated
            self.errors.pop("vrienden_personal", None)
            self.vrienden_personal_poll = None

    async def _fetch_vrienden_personal(self, iban, code, label):
        try:
            async with self.session.post(
                f"{vrienden_personal.RESULT_URL}/{code}/",
                params={"resultSize": 25}, data={"query": iban}, headers=POSTCODE_HEADERS,
                timeout=TIMEOUT, allow_redirects=False,
            ) as response:
                if response.status != 200:
                    raise SourceFormatError("De persoonlijke controle gaf geen geldige reactie.")
                payload = await response.json(content_type=None)
            return vrienden_personal.match_personal(payload, code, label)
        except _SOURCE_ERRORS:
            raise SourceFormatError("Controle niet gelukt. Probeer het later opnieuw.") from None

    async def _record_vrienden_personal(self, results):
        if not results:
            return
        async with self.lock:
            tickets = self.data.setdefault("vrienden_personal_results", {})
            changes = []
            for account_id, suffix, result in results:
                ticket = tickets.setdefault(account_id, {
                    "id": account_id, "product": "vrienden", "vrienden_kind": "personal",
                    "name": "Persoonlijke uitslag", "result": None, "history": {},
                })
                ticket["name"] = f"Persoonlijke uitslag · IBAN ••••{suffix}"
                changes.append((ticket, result))
            celebrations = self._apply("vrienden", changes)
            await self.store.async_save(self.data)
            self._fire_results()
            for celebration in celebrations:
                for listener in tuple(self.celebration_listeners):
                    listener(celebration)
            await self._deliver()

    async def check_vrienden_personal(self, code, entered_iban, account_id=""):
        async with self.vrienden_personal_lock:
            account = self.vrienden_private.get(account_id)
            if account_id and account is None:
                raise ValueError("Kies een opgeslagen IBAN.")
            existing_iban = account["iban"] if account else None
            iban = vrienden_personal.normalize_iban(entered_iban) if entered_iban else existing_iban
            if not iban:
                raise ValueError("Vul je IBAN in om persoonlijke uitslagen te controleren.")
            if any(row["iban"] == iban and key != account_id for key, row in self.vrienden_private.items()):
                raise ValueError("Dit IBAN staat al opgeslagen.")
            if code is None and iban == existing_iban:
                return None, account_id
            try:
                draws = await self.vrienden_personal_draws()
                if code is None:
                    # The first check starts with the latest published monthly draw.
                    code = max((draw for draw in draws if draw.startswith("V_MT_")), default=next(iter(draws)))
                if code not in draws:
                    raise ValueError("Deze trekking staat niet in de officiële uitslagchecker.")
                result = await self._fetch_vrienden_personal(iban, code, draws[code])
            except SourceFormatError:
                self.errors["vrienden_personal"] = "Persoonlijke controle niet gelukt."
                raise
            if iban != existing_iban:
                # A replacement starts its own history. Keep completed results on the old account.
                updated = {key: value for key, value in self.vrienden_private.items() if key != account_id}
                account_id = f"vrienden-personal-{uuid4().hex}"
                updated[account_id] = {"iban": iban, "known_draws": list(draws)}
                await self.vrienden_iban_store.async_save({"accounts": updated})
                self.vrienden_private = updated
            self.errors.pop("vrienden_personal", None)
            await self._record_vrienden_personal([(account_id, iban[-4:], result)])
            return result, account_id

    async def _poll_vrienden_personal(self, now):
        if not self.vrienden_private or self.vrienden_personal_lock.locked():
            return
        if self.vrienden_personal_poll and now - self.vrienden_personal_poll < timedelta(hours=6):
            return
        async with self.vrienden_personal_lock:
            self.vrienden_personal_poll = now
            try:
                draws = await self.vrienden_personal_draws()
            except SourceFormatError:
                self.errors["vrienden_personal"] = "Persoonlijke controle niet gelukt."
                return
            results = []
            failed = False
            tickets = self.data.get("vrienden_personal_results", {})
            for account_id, row in self.vrienden_private.items():
                history = tickets.get(account_id, {}).get("history", {})
                checked = set(row["known_draws"]) | set(history)
                for code, label in draws.items():
                    if code in checked:
                        continue
                    iban = row["iban"]
                    try:
                        result = await self._fetch_vrienden_personal(iban, code, label)
                    except SourceFormatError:
                        failed = True
                    else:
                        results.append((account_id, iban[-4:], result))
            await self._record_vrienden_personal(results)
            if failed:
                self.errors["vrienden_personal"] = "Een persoonlijke controle is niet gelukt."
            else:
                self.errors.pop("vrienden_personal", None)

    async def _vrienden_source(self, url, now, force, interval, parser, *, hourly=False):
        polled = self.vrienden_polls.get(url)
        elapsed = now.astimezone(UTC) - polled.astimezone(UTC) if polled else interval
        new_hour = hourly and polled and now.strftime("%Y%m%d%H%z") != polled.strftime("%Y%m%d%H%z")
        if force or (elapsed >= (INTERVAL if url in self.vrienden_errors or new_hour else interval)):
            self.vrienden_polls[url] = now
            try:
                self.vrienden_pages[url] = parser(await self._get_page(url))
            except _SOURCE_ERRORS:
                self.vrienden_errors.add(url)
            else:
                self.vrienden_errors.discard(url)
        return self.vrienden_pages.get(url)

    async def _vrienden(self, tickets, now, force):
        today = now.date()
        lots = [ticket for ticket in tickets if ticket["vrienden_kind"] == "lot"]
        bingo = [
            ticket for ticket in tickets if ticket["vrienden_kind"] == "bingo"
            and ticket["draw_date"] <= today.isoformat()
            and (ticket.get("play_mode") == "subscription" or ticket["result"]["status"] == "waiting")
        ]
        requests = {}
        if lots:
            requests[vrienden.HOURLY] = (timedelta(hours=1), vrienden.parse_hourly)
            requests[vrienden.RESULTS] = (
                timedelta(hours=1),
                lambda html: (vrienden.parse_daily(html, today), vrienden.daily_archive_urls(html)),
            )
        if bingo:
            requests[vrienden.BINGO] = (timedelta(hours=1), lambda html: vrienden.parse_bingo(html, today))
            if any(ticket["draw_date"] < (today - timedelta(days=today.weekday())).isoformat() for ticket in bingo):
                requests[vrienden.BINGO_ARCHIVE] = (timedelta(hours=6), lambda html: vrienden.parse_bingo(html, today))
        if lots:
            requests[vrienden.SCHEDULE] = (timedelta(days=1), lambda html: vrienden.parse_extra_draws(html, today))
        pages = await gather(*(self._vrienden_source(
            url, now, force, interval, parser, hourly=url == vrienden.HOURLY,
        ) for url, (interval, parser) in requests.items()))
        fetched = dict(zip(requests, pages, strict=True))
        if schedule := fetched.get(vrienden.SCHEDULE):
            existing = {(draw["key"], draw["draw"]): draw for draw in self.data["vrienden_draws"]}
            existing.update({(draw["key"], draw["draw"]): draw for draw in schedule})
            self.data["vrienden_draws"] = sorted(existing.values(), key=lambda draw: draw["publication"], reverse=True)
        for ticket in lots:
            # Personal results remain available through the official checker.
            extra_rounds = [draw for draw in self.data["vrienden_draws"] if draw["key"] in ticket["vrienden_extras"]]
            ticket["vrienden_calendar"] = extra_rounds

        changes = []
        by_number = {ticket["number"]: ticket for ticket in lots}
        daily, archive_urls = fetched.get(vrienden.RESULTS) or ([], [])
        historical = []
        for start in range(0, len(archive_urls), 4):
            batch = archive_urls[start:start + 4]
            historical.extend(await gather(*(self._vrienden_source(
                url, now, force, timedelta(days=1), lambda html, url=url: vrienden.parse_daily(html, today, url),
            ) for url in batch)))
        for entries in (fetched.get(vrienden.HOURLY), daily, *historical):
            for number, result in entries or []:
                if number in by_number:
                    changes.append((by_number[number], result))
        rounds = {
            day: (url, balls) for url in (vrienden.BINGO_ARCHIVE, vrienden.BINGO)
            for day, balls in (fetched.get(url) or {}).items()
        }
        for ticket in bingo:
            dates = [ticket["draw_date"]]
            if ticket.get("play_mode") == "subscription":
                dates = sorted(day for day in rounds if ticket["draw_date"] <= day <= today.isoformat()
                               and day not in ticket.get("history", {}))
            for day in dates:
                if day in rounds:
                    url, balls = rounds[day]
                    changes.append((ticket, vrienden.match_bingo({**ticket, "draw_date": day}, balls, url)))
        if any(url in self.vrienden_errors for url in (*requests, *archive_urls)):
            self.errors["vrienden"] = "Een openbare VriendenLoterij-bron is tijdelijk niet beschikbaar."
        else:
            self.errors.pop("vrienden", None)
        if requests and any(page is not None for page in pages):
            self.last_checked["vrienden"] = now.isoformat()
        return changes

    def _apply(self, product, changes, now=None):
        settings = self.data["settings"]
        mode = settings.get("mode", "off")
        eligible = {}
        celebrations = []
        prior_personal_wins = {
            period for entry in self.data.get("vrienden_personal_results", {}).values()
            for period, saved in entry["history"].items() if saved["status"] == "won"
        } if product == "vrienden" else set()
        for ticket, result in changes:
            previous = ticket["result"]
            history = ticket.setdefault("history", {})
            period = result["period"]
            if ticket.get("vrienden_kind") == "personal":
                saved = history.get(period)
                if saved and saved["status"] == "won":
                    continue
                history[period] = result
                if previous is None or result["draw_month"] >= previous["draw_month"]:
                    ticket["result"] = result
                is_new = result["status"] == "won" and period not in prior_personal_wins
            elif product == "vrienden":
                today = (now or dt_util.now(NL)).date()
                if period in history:
                    continue
                cutoff = (today - timedelta(days=364)).isoformat()
                if period < cutoff:
                    continue
                history[period] = result
                if previous["status"] == "waiting" or period >= previous["period"]:
                    ticket["result"] = result
                for old_period in tuple(history):
                    if old_period < cutoff:
                        del history[old_period]
                is_new = ticket["added"] <= period and period >= (today - timedelta(days=1)).isoformat()
            elif product in NUMBER_GAMES or (product == "eurojackpot" and ticket.get("play_mode") == "subscription"):
                historical = history.get(period)
                today = (now or dt_util.now(NL)).date()
                is_new = (
                    (historical is None or historical["status"] == "review")
                    and ticket["added"] <= period
                    and period >= (today - timedelta(days=1)).isoformat()
                )
                if previous["status"] == "waiting" or period >= previous["period"]:
                    ticket["result"] = result
                history[period] = result
                cutoff = (today - timedelta(days=364)).isoformat()
                for old_period in tuple(history):
                    if old_period < cutoff:
                        del history[old_period]
            else:
                if result["status"] == "waiting" and previous and previous["status"] != "waiting":
                    continue
                ticket["result"] = result
                if result["status"] in ("won", "postcode_win", "none", "review"):
                    history[period] = result
                    while len(history) > 12:
                        del history[min(history)]
                if product == "postcode":
                    is_new = previous and previous["period"] != period
                else:
                    is_new = previous["status"] == "waiting" and ticket["added"] <= period
            recurring_bingo = ticket["product"] == "vrienden" and ticket.get("vrienden_kind") == "bingo" and ticket.get("play_mode") == "subscription"
            if recurring_bingo:
                if not result.get("bingo_match"):
                    continue
            elif result["status"] not in ("won", "postcode_win", "none"):
                continue
            if is_new:
                eligible.setdefault(result["period"], []).append(result)
        reported_draws = self.data.setdefault("reported_draws", {})
        for period, results in eligible.items():
            winners = [item for item in results if item["status"] in ("won", "postcode_win")]
            key = f"{product}-{period}"
            title = f"{SOURCES[product]} · {results[0]['label']}"
            notify = product in settings.get("notify_products", SOURCES)
            if key not in reported_draws:
                reported_draws[key] = True
                self.result_events.append({
                    "product": product, "product_name": SOURCES[product], "notify": notify,
                    "draw": results[0]["label"], "period": period,
                    "status": "won" if winners else "none", "won": bool(winners),
                    "tickets": len(results), "winning_tickets": len(winners),
                    "details": [amount for item in winners for amount in automation_prizes(item)],
                    "url": f"/{PANEL}?trekking={key}",
                })
            if not notify:
                continue
            if winners and (settings.get("overlay") or settings.get("sound")):
                details = winners[0]["details"]
                celebrations.append({
                    "id": key, "product": product, "draw": results[0]["label"],
                    "detail": details[0] if len(winners) == 1 and details else f"{len(winners)} prijsresultaten",
                    "overlay": bool(settings.get("overlay")), "sound": bool(settings.get("sound")),
                    "url": f"/{PANEL}?trekking={key}",
                })
            bingo_match = any(item.get("bingo_match") for item in results)
            if mode == "off" or (not winners and not bingo_match and mode == "wins"):
                continue
            if bingo_match and not winners:
                summary = "Bingo-match voor je vaste getallen. Controleer je kaart van deze week"
            elif results[0]["period"].startswith("V_"):
                summary = "Prijs gevonden in je persoonlijke uitslag"
            elif product == "postcode":
                summary = "Prijs gevonden voor je postcode" if winners else "Geen openbare postcodeprijs gevonden"
            elif product == "staats":
                summary = "Prijs gevonden bij je Staatsloten" if winners else "Geen prijs op je loten"
            else:
                summary = f"Prijs gevonden bij je {SOURCES[product]}-loten" if winners else f"Geen prijs op je {SOURCES[product]}-loten"
            self.data["outbox"][key] = {
                "title": title,
                "message": f"{summary}. Tik voor details.",
                "pending_targets": list(settings["targets"]),
            }
        return celebrations

    async def _deliver(self):
        outbox = self.data["outbox"]
        if not outbox:
            return
        available = set(self.targets())
        failed = set()
        for key, message in list(outbox.items()):
            link = f"/{PANEL}?trekking={key}"
            pending = message["pending_targets"]
            payload = {
                "title": message["title"], "message": message["message"],
                "data": {"url": link, "clickAction": link, "tag": f"{DOMAIN}-{key}"},
            }
            for target in tuple(pending):
                if target not in available or target in failed:
                    continue
                try:
                    await self.hass.services.async_call("notify", target, payload, blocking=True)
                except Exception:
                    failed.add(target)
                    _LOGGER.warning("Nederlandse Loterijen kon een mobiele melding niet bezorgen")
                    continue
                pending.remove(target)
                if not pending:
                    del outbox[key]
                await self.store.async_save(self.data)
            if key in outbox and not pending:
                del outbox[key]
                await self.store.async_save(self.data)

    async def refresh(self, *, force=False):
        async with self.lock:
            now = dt_util.now(NL)
            if force and self.last_attempt and now - self.last_attempt < timedelta(seconds=30):
                return
            self.last_attempt = now
            celebrations = []
            existing_fetch = {"staats": self._staats, "postcode": self._postcode, "eurojackpot": self._eurojackpot}
            for product in SOURCES:
                tickets = [
                    item for item in self.data["tickets"].values()
                    if item["product"] == product and (product == "postcode" or item.get("active", True))
                ]
                if not tickets:
                    self.errors.pop(product, None)
                    continue
                try:
                    if product == "vrienden":
                        changes = await self._vrienden(tickets, now, force)
                    elif product in NUMBER_GAMES:
                        changes = await self._number_game(product, tickets, now, force)
                    else:
                        changes = await existing_fetch[product](tickets, now, force)
                except _SOURCE_ERRORS:
                    self.errors[product] = "Uitslagbron tijdelijk niet beschikbaar. De laatst gecontroleerde uitslag blijft zichtbaar."
                    if product not in self.last_checked:
                        _LOGGER.debug("Uitslagcontrole voor %s kon niet worden afgerond", product)
                    continue
                if changes:
                    celebrations.extend(self._apply(product, changes, now))
                    self.last_checked[product] = now.isoformat()
                if product != "vrienden":
                    self.errors.pop(product, None)
            await self.store.async_save(self.data)
            self._fire_results()
            for celebration in celebrations:
                for listener in tuple(self.celebration_listeners):
                    listener(celebration)
            await self._deliver()
        await gather(*(self._refresh_jackpot(now, product) for product in JACKPOT_SOURCES))
        await self._archive_postcode(now)
        await self._poll_vrienden_personal(now)
        self.async_updated()

    def _fire_results(self):
        """Put each new draw result on the event bus so automations can react."""
        events, self.result_events = self.result_events, []
        for event in events:
            self.hass.bus.async_fire(EVENT_RESULT, event)

    def async_updated(self):
        """Tell the optional entities that tickets, results or jackpots changed."""
        for listener in tuple(self.update_listeners):
            listener()
