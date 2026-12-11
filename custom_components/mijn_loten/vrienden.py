"""Public VriendenLoterij results and local Bingo matching."""

from datetime import date, datetime, timedelta
from html import unescape
import re

from .results import MONTHS, SourceFormatError

HOME = "https://www.vriendenloterij.nl"
RESULTS = f"{HOME}/uitslagen/"
DAILY_ARCHIVE = f"{RESULTS}informatie/dagelijkse-bekendmaking/archief/"
HOURLY = f"{RESULTS}informatie/dagelijkse-bekendmaking/elk-uur"
SCHEDULE = f"{HOME}/hoe-werkt-het/trekkingen"
BINGO = f"{RESULTS}win/uitslagen-bingo"
BINGO_ARCHIVE = f"{BINGO}/bingo-uitslagen-archief"
EXTRAS = {"pasen": "Paastrekking", "herfst": "Herfsttrekking", "kerst": "Kersttrekking"}
LOT = r"[0-9]{5}-[A-Z]{2}"
_ROWS = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S | re.I)
_TAGS = re.compile(r"<[^>]*>")
_DATE = r"([0-9]{1,2}) (" + "|".join(MONTHS) + r")(?: (20[0-9]{2}))?"
_BINGO_ROW = re.compile(r"([0-9]{1,2})e getrokken bal:\s*([0-9]{1,2})\s*(.+)", re.I)
_WIN = re.compile(r"\bU wint\s+(.+)", re.I)


def clean(html):
    return " ".join(unescape(_TAGS.sub(" ", html)).split())


def dates(text, reference):
    for match in re.finditer(_DATE, text, re.I):
        day, month, year = match.groups()
        month = MONTHS.index(month.lower()) + 1
        try:
            candidate = date(int(year or reference.year), month, int(day))
            if not year and candidate > reference:
                candidate = candidate.replace(year=candidate.year - 1)
        except ValueError:
            continue
        yield candidate


def checked_result(period, label, status, url, details=(), amount=None):
    value = {"period": period, "label": label, "status": status, "url": url, "details": list(details)}
    if amount is not None:
        value["amount"] = amount
    return value


def prepare_tickets(data, today):
    kind = data.get("vrienden_kind", "lot")
    if kind == "bingo":
        numbers = data.get("vrienden_bingo", [])
        if len(numbers) != 15 or len(set(numbers)) != 15 or any(not 1 <= value <= 45 for value in numbers):
            raise ValueError("Vul precies 15 verschillende bingogetallen van 1 t/m 45 in.")
        try:
            day = date.fromisoformat(data.get("draw_date", ""))
        except ValueError as err:
            raise ValueError("Kies de maandag waarop deze kaart verschijnt.") from err
        if day.weekday() or not today - timedelta(days=364) <= day <= today + timedelta(days=14):
            raise ValueError("Kies een maandag binnen de beschikbare Bingoperiode.")
        mode = data.get("play_mode", "single")
        if mode not in ("single", "subscription"):
            raise ValueError("Kies één week of doorlopende invoer.")
        return [{
            "vrienden_kind": kind, "draw_date": day.isoformat(), "vrienden_bingo": sorted(numbers),
            "play_mode": mode,
            "result": checked_result(day.isoformat(), "Eredivisie Bingo", "waiting", BINGO),
        }]
    values = data.get("numbers", [])
    numbers = [re.sub(r"\s+", "", value).upper().replace("-", "") for value in values]
    if not numbers or any(not re.fullmatch(r"[0-9]{5}[A-Z]{2}", value) for value in numbers):
        raise ValueError("Vul per regel vijf cijfers en twee letters in, bijvoorbeeld 12345-AB.")
    if len(set(numbers)) != len(numbers):
        raise ValueError("Een VriendenLoterij-lotnummer staat dubbel in de invoer.")
    extras = list(dict.fromkeys(data.get("vrienden_extras", [])))
    if any(extra not in EXTRAS for extra in extras):
        raise ValueError("Onbekende extra trekking.")
    return [{
        "vrienden_kind": kind, "number": f"{number[:5]}-{number[5:]}", "vrienden_extras": extras,
        "result": checked_result("", "VriendenLoterij", "waiting", RESULTS),
    } for number in numbers]


def _cash(number, moment, euros, url):
    kind = {1000: "Uurprijs", 10000: "Dagprijs", 100000: "Weekprijs", 1000000: "Maandhoofdprijs"}[euros]
    period = moment.strftime("%Y-%m-%d") + f"-{kind.lower()}"
    if euros == 1000:
        period += moment.strftime("-%H%M")
    when = moment.strftime("%d-%m-%Y %H:%M" if euros == 1000 else "%d-%m-%Y")
    amount = f"€ {euros:,}".replace(",", ".")
    return number, checked_result(period, f"{kind} · {when}", "won", url, [f"{kind} {amount}"], euros * 100)


def parse_hourly(html):
    prizes = []
    for row in _ROWS.findall(html):
        match = re.fullmatch(rf"({LOT}) ([0-9]{{2}}-[0-9]{{2}}-[0-9]{{4}} [0-9]{{2}}:[0-9]{{2}}:[0-9]{{2}})", clean(row))
        if match:
            number, timestamp = match.groups()
            prizes.append(_cash(number, datetime.strptime(timestamp, "%d-%m-%Y %H:%M:%S"), 1000, HOURLY))
    if not prizes:
        raise SourceFormatError("Geen herkenbare openbare uurprijzen")
    return prizes


_PUBLIC_MONEY = r"(10\.000|100\.000|1\.000\.000)"
_DAILY_GROUP = re.compile(r'<div\s+class="daily-prizes-day(?:\s[^"]*)?"[^>]*>', re.I)
_ARCHIVE_HREF = re.compile(
    r'''\bhref=["'](/uitslagen/informatie/dagelijkse-bekendmaking/archief/winnende-lotnummers-[a-z0-9-]+)["']''',
    re.I,
)


def daily_archive_urls(html):
    """Discover published archives on the official results page."""
    return list(dict.fromkeys(f"{HOME}{path}" for path in _ARCHIVE_HREF.findall(html)))[:12]


def parse_daily(html, today, url=RESULTS):
    prizes = []
    for row in _ROWS.findall(html):
        text = clean(row)
        number = re.match(LOT, text)
        amount = re.search(rf"Geldprijs\s*€\s*{_PUBLIC_MONEY}\b", text)
        day = next(dates(text, today), None)
        if number and amount and day and day <= today:
            prizes.append(_cash(number[0], day, int(amount[1].replace(".", "")), url))

    # Additional prizes within the same day reuse the calendar icon on the first row.
    for block in _DAILY_GROUP.split(html)[1:]:
        time = re.search(r"<time\b[^>]*>(.*?)</time>", block, re.S | re.I)
        if not time:
            continue
        parts = [clean(part) for part in re.findall(r"<text\b[^>]*>(.*?)</text>", time[1], re.S | re.I)]
        if len(parts) != 3:
            continue
        month = next((name for name in MONTHS if name.startswith(parts[2].lower())), "")
        day = next(dates(f"{parts[0]} {month}", today), None)
        if not day or not today - timedelta(days=95) <= day <= today:
            continue
        for item in re.split(r'<div\s+class="item"[^>]*>', block, flags=re.I)[1:]:
            amount = re.search(rf'alt="Geldprijs\s*€\s*{_PUBLIC_MONEY}[^"]*"', item, re.I)
            number = re.search(r'<span\s+class="vllotnumber"[^>]*>\s*<span>\s*(' + LOT + r')\s*</span>', item, re.I)
            if amount and number:
                prizes.append(_cash(number[1].upper(), day, int(amount[1].replace(".", "")), url))
    if not prizes:
        raise SourceFormatError("Geen herkenbare openbare dag- en weekprijzen")
    return prizes


def parse_extra_draws(html, today):
    draws = []
    for row in _ROWS.findall(html):
        text = clean(row)
        for key, label in EXTRAS.items():
            if not text.casefold().startswith(label.casefold() + " "):
                continue
            found = list(dates(text, today))
            if len(found) == 2:
                draw, publication = found
                draws.append({
                    "key": key, "draw": draw.isoformat(), "publication": publication.isoformat(),
                    "label": f"{label} {draw.year}", "url": RESULTS,
                })
    if not draws:
        raise SourceFormatError("Geen herkenbare extra trekkingen")
    return draws


def parse_bingo(html, today):
    draws = {}
    headings = list(re.finditer(r"VriendenLoterij Eredivisie Bingo(?: uitslagen)?\s+(" + _DATE + ")", html, re.I))
    for index, heading in enumerate(headings):
        day = next(dates(heading[1], today), None)
        end = headings[index + 1].start() if index + 1 < len(headings) else len(html)
        rows = [match.groups() for row in _ROWS.findall(html[heading.end():end])
                if (match := _BINGO_ROW.fullmatch(clean(row)))]
        if day and day.weekday() == 0 and [int(row[0]) for row in rows] == list(range(1, 37)):
            balls = [int(row[1]) for row in rows]
            if len(set(balls)) == 36 and all(1 <= ball <= 45 for ball in balls):
                draws[day.isoformat()] = list(zip(balls, (row[2] for row in rows), strict=True))
    if not draws:
        raise SourceFormatError("Geen complete openbare Bingotrekking")
    return draws


def match_bingo(ticket, balls, url):
    missing = set(ticket["vrienden_bingo"])
    day = ticket["draw_date"]
    label = f"Eredivisie Bingo · {date.fromisoformat(day):%d-%m-%Y}"
    for index, (ball, description) in enumerate(balls, start=1):
        missing.discard(ball)
        if missing:
            continue
        prize = _WIN.search(description)
        if not prize:
            return checked_result(day, label, "review", url, [
                f"Volle kaart bij bal {index}. Controleer of je de juiste week en kaart hebt gekozen.",
            ])
        text = prize[1]
        money = re.fullmatch(r"€\s*([0-9.]+)(?:,-)?", text)
        value = int(money[1].replace(".", "")) * 100 if money else None
        if ticket.get("play_mode") == "subscription":
            result = checked_result(day, label, "review", url, [
                f"Vaste getallen compleet na {index} ballen.",
                f"Prijs bij deze bal: {text}. Vergelijk eerst je kaart van deze week.",
            ])
            result["bingo_match"] = True
            return result
        return checked_result(day, label, "won", url, [text, f"Volle kaart na {index} ballen"], value)
    return checked_result(day, label, "none", url, ["Geen volle kaart na 36 ballen."])
