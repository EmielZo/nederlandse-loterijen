"""Read official public results without sending Staatslot numbers upstream."""

from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime
from html.parser import HTMLParser
import json
import re
from urllib.parse import urljoin, urlsplit

STAATS_HOME = "https://staatsloterij.nederlandseloterij.nl/"
STAATS_URL = f"{STAATS_HOME}trekkingsuitslag"
POSTCODE_URL = "https://www.postcodeloterij.nl/uitslagen"
POSTCODE_API = "https://www.postcodeloterij.nl/public/rest/drawresults/winnings/NPL"
EUROJACKPOT_HOME = "https://eurojackpot.nederlandseloterij.nl/"
EUROJACKPOT_URL = f"{EUROJACKPOT_HOME}uitslag"
EURO_POULE_URL = "https://eurojackpot.nederlandseloterij.nl/poulespel"
EURO_POULE_API = "https://eurojackpot.nederlandseloterij.nl/api/poule-spel"
EUROJACKPOT_TIERS = {
    (5, 2), (5, 1), (5, 0), (4, 2), (4, 1), (3, 2),
    (4, 0), (2, 2), (3, 1), (3, 0), (1, 2), (2, 1),
}
POSTCODE_HEADERS = {
    "Accept": "text/html,application/json",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
    ),
}
MONTHS = (
    "januari februari maart april mei juni juli augustus september oktober november december"
).split()
TICKET_PATTERN = r"[A-Z]{2}[0-9]{5}"
POSTCODE_PATTERN = r"[1-9][0-9]{3}[A-Z]{2}"
POSTCODE_DRAW_CODES = {
    "monthly": r"P_MT_P[0-9]{4}(?:0[1-9]|1[0-2])",
    "thirteenth": r"P_ET_P[0-9]{4}13",
    "fourteenth": r"P_ET_P[0-9]{4}14",
    "bonus": r"P_BG_P[0-9]{4}(?:0[1-9]|1[0-2])",
}
POSTCODE_DRAW_LABELS = {
    "monthly": "Maandtrekking", "thirteenth": "13e trekking",
    "fourteenth": "14e trekking", "bonus": "Bonustrekking",
}
STAATS_GROUPS = {"straatje": 10, "straat": 10, "boulevardje": 100, "boulevard": 100}
_NUXT = re.compile(r'<script\b[^>]*\bdata-nuxt-data(?:=|\s)[^>]*>(.*?)</script>', re.S)
_PRIZE_AMOUNT = re.compile(r"€\s*([0-9]+(?:\.[0-9]{3})*(?:,[0-9]{2})?)(?![0-9.,]*[0-9])")


def automation_prizes(result):
    """Expose amounts without copying descriptions that can contain ticket numbers."""
    return [
        f"€ {amount}"
        for detail in result.get("details", [])
        for amount in _PRIZE_AMOUNT.findall(detail)
    ]


class SourceFormatError(ValueError):
    """A source response could not be verified."""


def valid_eurojackpot_numbers(numbers, size, maximum):
    return (
        len(numbers) == size and all(type(value) is int and 1 <= value <= maximum for value in numbers)
        and len(set(numbers)) == size
    )


class _EurojackpotPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_draw_selector = False
        self.draw_date = ""
        self.in_winning_ball = False
        self.bonus_ball = False
        self.numbers = []
        self.bonus = []
        self.prizes = {}
        self.field = ""
        self.text = []
        self.tier = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        if tag == "select":
            self.in_draw_selector = attrs.get("id") == "draw-select"
        elif tag == "option" and self.in_draw_selector and "selected" in attrs:
            self.draw_date = attrs.get("value", "")
        elif tag == "li":
            self.in_winning_ball = "winning-numbers__item" in classes
            self.bonus_ball = "winning-numbers__item--bonus" in classes
        elif tag == "winning-number-animation" and self.in_winning_ball:
            numbers = self.bonus if self.bonus_ball else self.numbers
            numbers.append(int(attrs.get(":winning-number", "")))
        elif tag == "th" and "prize-table__winning-title" in classes:
            self.field, self.text = "tier", []
        elif tag == "td" and "prize-table__winning-sum" in classes:
            self.field, self.text = "amount", []

    def handle_data(self, data):
        if self.field:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == "select":
            self.in_draw_selector = False
        elif tag == "li":
            self.in_winning_ball = False
        elif tag == "th" and self.field == "tier":
            match = re.fullmatch(r"(\d) getal(?:len)?\s*\+\s*(\d) bonusgetal(?:len)? goed", "".join(self.text).strip())
            self.tier = tuple(map(int, match.groups())) if match else None
            self.field = ""
        elif tag == "td" and self.field == "amount":
            text = " ".join("".join(self.text).split())
            if self.tier and (re.fullmatch(r"€\s*[\d.]+,\d{2}", text) or text.casefold() == "niet gevallen"):
                self.prizes[self.tier] = text if text.startswith("€") else None
            self.field = ""
            self.tier = None


def parse_eurojackpot(page, draw_date):
    """Verify the selected draw, all seven balls and the complete prize table."""
    data = _EurojackpotPage()
    try:
        data.feed(page)
    except ValueError as err:
        raise SourceFormatError("De getrokken Eurojackpot-getallen konden niet worden gelezen") from err
    if data.draw_date != draw_date:
        return None
    if (
        not valid_eurojackpot_numbers(data.numbers, 5, 50)
        or not valid_eurojackpot_numbers(data.bonus, 2, 12)
        or data.prizes.keys() != EUROJACKPOT_TIERS
    ):
        raise SourceFormatError("De Eurojackpot-uitslag of het prijzenschema is onvolledig")
    return data


def match_eurojackpot(draw, ticket):
    main = len(set(ticket["euro_numbers"]) & set(draw.numbers))
    bonus = len(set(ticket["euro_bonus"]) & set(draw.bonus))
    tier = (main, bonus)
    prize = draw.prizes.get(tier)
    details = [prize] if prize else []
    details.append(f"{main} van 5 getallen en {bonus} van 2 bonusgetallen goed")
    status = "won" if prize else ("review" if tier in draw.prizes else "none")
    return _result(
        draw.draw_date, status, f"{EUROJACKPOT_URL}?date={draw.draw_date}", details, draw_label(draw.draw_date),
    )


def match_eurojackpot_lines(draw, lines):
    results = [match_eurojackpot(draw, line) for line in lines]
    if len(results) == 1:
        return results[0]
    wins = sum(result["status"] == "won" for result in results)
    review = any(result["status"] == "review" for result in results)
    summary = [f"Prijs op {wins} van {len(results)} speelrijen"] if wins else []
    summary.extend(
        f"Speelrij {index} · {' · '.join(result['details'])}"
        for index, result in enumerate(results, 1)
    )
    return {
        **results[0], "status": "won" if wins else ("review" if review else "none"), "details": summary,
    }


def parse_euro_poule(data):
    """Read the confirmed draw and net share from the official Poulespel response."""
    try:
        info = data["pouleGameInformation"]
        day = date.fromisoformat(info["drawDate"][:10])
        shares, total = info["numberOfShares"], info["totalNumberOfSharesInPouleGame"]
        if type(shares) is not int or type(total) is not int or not 1 <= shares <= total:
            raise ValueError
        draw_status = data["drawStatus"]
        if draw_status not in ("PUBLISHED", "OPEN_FOR_SALES", "CLOSED_FOR_SALES", "OTHER"):
            raise ValueError
        details = [f"Jouw aandelen: {shares} van {total}"]
        if draw_status != "PUBLISHED":
            status = "waiting"
        else:
            share = info["totalWinningsNetPerShare"]
            if type(share) is not int or share < 0:
                raise ValueError
            status = "won" if share else "none"
            if share:
                details.insert(0, f"{euro(share * shares)} netto")
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise SourceFormatError("De Poulespel-uitslag kon niet worden gelezen") from err
    iso = day.isoformat()
    return _result(iso, status, EURO_POULE_URL, details, f"Poulespel · {draw_label(iso)}")


def euro(cents):
    """Format integer euro cents using Dutch separators."""
    whole, remainder = divmod(cents, 100)
    return f"€ {whole:,}".replace(",", ".") + f",{remainder:02d}"


def draw_label(iso_date):
    day = date.fromisoformat(iso_date)
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def _result(period, status, url, details=(), label=None):
    return {
        "period": period, "label": label or period, "status": status, "url": url,
        "details": list(details),
    }


def waiting(date_text):
    return _result(date_text, "waiting", STAATS_URL, label=draw_label(date_text))


def _official_staats_url(path):
    candidate = urljoin(STAATS_URL, path)
    parts = urlsplit(candidate)
    if (
        parts.scheme != "https"
        or parts.netloc != urlsplit(STAATS_URL).netloc
        or not re.fullmatch(r"/trekkingsuitslag(?:/[a-z0-9-]+)?", parts.path)
        or parts.query or parts.fragment
    ):
        raise SourceFormatError("Onverwachte link naar een Staatsloterijtrekking")
    return candidate


def staats_archive_url(day):
    """A historical page still needs to confirm the exact date."""
    if day.month == 12 and day.day == 31:
        slug = "oudejaarstrekking"
    elif day.month == 4 and day.day in (26, 27):
        slug = "koningsdagtrekking"
    else:
        slug = f"{day.day}-{MONTHS[day.month - 1]}-trekking"
    return f"{STAATS_URL}/{slug}"


def _expand(nodes, index, depth=0):
    """Resolve the simple indexed objects in the public Nuxt payload."""
    if type(index) is not int or index < -1 or index >= len(nodes) or depth > 24:
        raise SourceFormatError("Onbekende structuur in de Staatsloterij-uitslag")
    if index == -1:
        return None
    item = nodes[index]
    if isinstance(item, dict):
        return {key: _expand(nodes, value, depth + 1) for key, value in item.items()}
    if isinstance(item, list):
        return [_expand(nodes, value, depth + 1) for value in item]
    return item


def parse_staats_jackpot(page, now):
    """Read the amount in cents for the next regular draw from the official homepage."""
    match = _NUXT.search(page)
    if not match:
        raise SourceFormatError("De Staatsloterij-site bevat geen jackpotgegevens")
    try:
        nodes = json.loads(match[1])
        block_type = nodes.index("JackpotContentBlockViewModel")
        upcoming = []
        for node in nodes:
            if not isinstance(node, dict) or node.get("_type") != block_type:
                continue
            draw = _expand(nodes, node["draw"])
            amount = _expand(nodes, node["jackpotAmount"])
            if not draw or draw.get("gameType") != "Regulier" or type(amount) is not int or amount <= 0:
                continue
            expires = datetime.fromisoformat(draw["publishDateTime"])
            day = datetime.fromisoformat(draw["drawDate"]).date()
            if expires.tzinfo is not None and expires > now and day.day == 10:
                upcoming.append((expires, day, amount))
        if not upcoming:
            return None
        expires, day, amount = min(upcoming)
        amount_label = euro(amount)
        return {
            "amount": amount_label.removesuffix(",00"), "date": day.isoformat(),
            "expires_at": expires.isoformat(),
        }
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise SourceFormatError("De officiële jackpotstand kon niet worden gelezen") from err


def parse_eurojackpot_jackpot(page, now):
    """Read the expected jackpot for the upcoming draw on the official homepage."""
    match = _NUXT.search(page)
    if not match:
        raise SourceFormatError("De Eurojackpot-site bevat geen jackpotgegevens")
    try:
        nodes = json.loads(match[1])
        block_type = nodes.index("HomePageUpcomingDrawInfoFuture")
        upcoming = []
        for node in nodes:
            if not isinstance(node, dict) or node.get("_type") != block_type:
                continue
            draw = datetime.fromisoformat(_expand(nodes, node["drawDateTime"]))
            amount = _expand(nodes, node["jackpotAmount"])
            if (
                draw.tzinfo is not None and draw > now and draw.weekday() in (1, 4)
                and type(amount) is int and amount > 0
            ):
                upcoming.append((draw, amount))
        if not upcoming:
            return None
        draw, amount = min(upcoming)
        return {
            "amount": euro(amount).removesuffix(",00"), "date": draw.date().isoformat(),
            "expires_at": draw.isoformat(),
        }
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise SourceFormatError("De officiële Eurojackpot-stand kon niet worden gelezen") from err


@dataclass
class StaatsDraw:
    """A published draw or the metadata for an upcoming draw."""

    date: str
    url: str
    published_at: datetime
    hidden: bool
    fraction: str
    has_xl: bool
    regular: list
    xl: list
    archive: list

    def archive_url(self, day):
        label = f"{day.day} {MONTHS[day.month - 1]}"
        for link in self.archive:
            description = link["text"].lower()
            if re.match(rf"{label}(?![a-z])", description) and str(day.year) in description:
                return _official_staats_url(link["url"])
            if day.month == 12 and day.day == 31 and description == f"oudejaarstrekking {day.year}":
                return _official_staats_url(link["url"])
        return staats_archive_url(day)


def parse_staats(page):
    match = _NUXT.search(page)
    if not match:
        raise SourceFormatError("De Staatsloterij-uitslag bevat geen uitslaggegevens")
    try:
        nodes = json.loads(match[1])
        if not isinstance(nodes, list):
            raise SourceFormatError("Onbekend uitslagformaat")
        model_index = nodes.index("DrawResultPageViewModel")
        model, = (
            node for node in nodes
            if isinstance(node, dict) and node.get("_pageType") == model_index
        )

        def read(key):
            return _expand(nodes, model[key])

        draw = read("draw")
        published_at = datetime.fromisoformat(draw["publishDateTime"])
        if published_at.tzinfo is None:
            raise SourceFormatError("Publicatietijd zonder tijdzone")
        draw_date = datetime.fromisoformat(draw["drawDate"]).date().isoformat()
        return StaatsDraw(
            draw_date, _official_staats_url(read("canonical")), published_at,
            read("hideDrawResults"), draw["fractionType"], draw["hasXl"],
            read("drawResults"), read("xlDrawResults"), read("draws"),
        )
    except (ValueError, KeyError, TypeError, IndexError, AttributeError) as err:
        raise SourceFormatError("Staatsloterij-uitslag kon niet worden gelezen") from err


def _best_row(groups, ticket, *, xl):
    if not isinstance(groups, list) or {group["digit"] for group in groups} != set(range(10)):
        raise SourceFormatError("Onvolledige prijzentabel")
    checked = 0
    best = None
    best_score = -1
    for group in groups:
        for row in group["prizeRows"]:
            number = row["ticketNumber"]
            letters, digits = number["letters"], number["numbers"]
            if not re.fullmatch(r"[A-Z]{2}|\.\.", letters):
                raise SourceFormatError("Onbekend patroon voor serieletters")
            pattern = r"[0-9]+\.*" if xl else r"\.*[0-9]+"
            if len(digits) != 5 or not re.fullmatch(pattern, digits):
                raise SourceFormatError("Onbekend patroon voor lotcijfers")
            checked += 1
            if re.fullmatch(letters + digits, ticket):
                score = sum(character != "." for character in letters + digits)
                if score > best_score:
                    best, best_score = row, score
                elif score == best_score and best["winningDetails"] != row["winningDetails"]:
                    raise SourceFormatError("Conflicterende prijzen met hetzelfde lotnummer")
    if not checked:
        raise SourceFormatError("Lege prijzentabel")
    return best


def _details(row, fractional):
    if row is None:
        return []
    winnings = row["winningDetails"]
    amount = winnings["winningsPerTicketFractional" if fractional else "winningsPerTicket"]
    goods = winnings["prizeInKindDetailsTicketFractional" if fractional else "prizeInKindDetailsTicket"]
    details = []
    if type(amount) is int and amount >= 0:
        if amount:
            details.append(euro(amount))
    elif isinstance(amount, str) and amount.strip():
        details.append(row.get("text") or row.get("title") or amount)
    else:
        raise SourceFormatError("Onbekend prijsbedrag")
    for item in goods:
        name, count = item["name"], item["numberOfPrizesWon"]
        details.append(f"{count} × {name}" if count > 1 else name)
    return details


def match_staats(draw, ticket, now):
    """Select the most specific published cumulative prize, plus any XL prize."""
    day = ticket["draw_date"]
    if draw.date != day or draw.hidden or now < draw.published_at:
        return waiting(day)
    fraction = ticket["fraction"]
    if fraction != "whole" and fraction != draw.fraction:
        return _result(day, "review", draw.url, ["Controleer het gekozen lotdeel."], draw_label(day))
    if ticket["xl"] and not draw.has_xl:
        return _result(day, "review", draw.url, ["Deze trekking heeft geen XL-uitslag."], draw_label(day))
    try:
        best = _best_row(draw.regular, ticket["number"], xl=False)
        details = _details(best, fraction != "whole")
        if ticket["xl"]:
            if draw.xl and all(group["prizeRows"] == [] for group in draw.xl):
                return _result(
                    day, "review", draw.url,
                    [*details, "De openbare uitslag bevat geen XL-prijzentabel."], draw_label(day),
                )
            best_xl = _best_row(draw.xl, ticket["number"], xl=True)
            details += [f"XL: {label}" for label in _details(best_xl, fraction != "whole")]
    except (KeyError, TypeError, AttributeError) as err:
        raise SourceFormatError("Onbekende prijzentabel") from err
    return _result(day, "won" if details else "none", draw.url, details, draw_label(day))


def match_staats_entry(draw, ticket, now):
    """Match a bundle using the full printed number of each constituent lot."""
    numbers = ticket.get("numbers")
    if not numbers:
        return match_staats(draw, ticket, now)
    grouped = [match_staats(draw, {**ticket, "number": number}, now) for number in numbers]
    combined = grouped[0].copy()
    if combined["status"] == "waiting":
        return combined
    items = [
        f"{number}: {', '.join(result['details'])}"
        for number, result in zip(numbers, grouped, strict=True) if result["details"]
    ]
    if any(item["status"] == "review" for item in grouped):
        combined["status"] = "review"
        if all(item["details"] == grouped[0]["details"] for item in grouped):
            items = grouped[0]["details"]
    else:
        wins = sum(item["status"] == "won" for item in grouped)
        combined["status"] = "won" if wins else "none"
        if wins:
            items.insert(0, f"Prijs op {wins} van {len(numbers)} loten")
    combined["details"] = items
    return combined


class _PostcodeDrawOptions(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_draw_selector = False
        self.codes = {}

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "select":
            self.in_draw_selector = attributes.get("id") == "drawcodeselector"
        key = attributes.get("value") or ""
        if self.in_draw_selector and tag == "option":
            for draw_kind, pattern in POSTCODE_DRAW_CODES.items():
                if re.fullmatch(pattern, key):
                    self.codes.setdefault(draw_kind, []).append(key)
                    break

    def handle_endtag(self, tag):
        if tag == "select":
            self.in_draw_selector = False


def postcode_draw_codes(page):
    """Return all published draw codes from the official results selector."""
    options = _PostcodeDrawOptions()
    options.feed(page)
    if "monthly" not in options.codes:
        raise SourceFormatError("De openbare trekkingenlijst is niet gevonden")
    return {kind: sorted(set(codes)) for kind, codes in options.codes.items()}


def postcode_draw_date(code):
    """Return confirmed draw dates from the official calendar and bonus page."""
    special = {
        "P_ET_P202613": "2026-06-30",
        "P_ET_P202614": "2027-01-01",
        "P_BG_P202607": "2026-07-15",
        "P_MT_P202612": "2027-01-01",
        "P_ET_P202713": "2027-06-30",
        "P_ET_P202714": "2028-01-01",
        "P_MT_P202712": "2028-01-01",
    }
    if code in special:
        return special[code]
    if re.fullmatch(r"P_MT_P202[67](?:0[1-9]|1[01])", code):
        year = int(code[6:10])
        month = int(code[10:])
        return date(year, month, monthrange(year, month)[1]).isoformat()
    return None


def postcode_draw_label(kind, code):
    year = code[6:10]
    if kind == "monthly":
        return f"{MONTHS[int(code[10:]) - 1].capitalize()} {year}"
    return f"{POSTCODE_DRAW_LABELS[kind]} {year}"


def postcode_waiting(draw_kind):
    return _result("", "waiting", POSTCODE_URL, label=POSTCODE_DRAW_LABELS[draw_kind])


def match_postcode(data, code):
    """Parse only a confirmed published public draw, with postcode-level wording."""
    try:
        draw_kind = next(
            kind for kind, pattern in POSTCODE_DRAW_CODES.items() if re.fullmatch(pattern, code)
        )
        label = postcode_draw_label(draw_kind, code)
        count = data["prizeCount"]
        raw = data["wonPrizes"]
        enriched = data["enrichedData"]
        if type(count) is not int or count < 0 or not isinstance(raw, list) or not isinstance(enriched, list):
            raise ValueError
        if not count and (raw or enriched):
            raise ValueError
        details = [item["description"] for item in raw if item.get("hasWon") is True]
        titles = [item.get("prizeTitle") for item in enriched]
        if len(titles) == len(details) and all(titles):
            details = titles
        if not all(isinstance(item, str) and item.strip() for item in details):
            raise ValueError
        if count and not details:
            details = ["Bekijk de officiële uitslag voor de prijsdetails."]
        if count > len(details) and raw:
            details.append("De officiële uitslag kan meer prijzen tonen.")
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, StopIteration) as err:
        raise SourceFormatError("Onbekend antwoord van de Postcode Loterij") from err
    return _result(code, "postcode_win" if count else "none", POSTCODE_URL, details, label)
