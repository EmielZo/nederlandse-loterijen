"""Public draws and ticket matching for Lotto, Lucky Day and Miljoenenspel."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
import json
import re

from .results import _expand, _NUXT, _result, draw_label, euro, SourceFormatError

LOTTO_HOME = "https://lotto.nederlandseloterij.nl/"
MILLION_PATTERN = re.compile(r"[0-9]{5}[A-Z]")
MILLION_API = "https://miljoenenspel-api.nederlandseloterij.nl/api/draw-results/"
NUMBER_GAMES = {"lotto": "Lotto", "luckyday": "Lucky Day", "miljoenenspel": "Miljoenenspel"}
PUBLISH_TIMES = {"eurojackpot": (22, 0), "lotto": (21, 0), "luckyday": (19, 0), "miljoenenspel": (21, 30)}
# Integer entries are multipliers. "free" represents a free entry of equal value.
# Indexed by (numbers played, numbers matched).
LUCKY_PRIZES = {
    1: {1: 2},
    2: {1: "free", 2: 5},
    3: {2: 2, 3: 16},
    4: {2: 1, 3: 5, 4: 20},
    5: {0: "free", 3: 2, 4: 8, 5: 200},
    6: {3: 1, 4: 5, 5: 20, 6: 1000},
    7: {3: 1, 4: 2, 5: 10, 6: 100, 7: 2000},
    8: {4: 2, 5: 8, 6: 20, 7: 200, 8: 20000},
    9: {0: 1, 4: 1, 5: 2, 6: 8, 7: 100, 8: 2000, 9: 100000},
    10: {0: 2, 4: 1, 5: 2, 6: 5, 7: 20, 8: 200, 9: 4000, 10: 300000},
}
LOTTO_PRIZES = {(2, False): "free", (2, True): 600, (3, False): 800, (3, True): 1500,
                (4, False): 5000, (4, True): 10000, (5, False): 100000, (5, True): 10000000}
LOTTO_45_PRIZES = {4: {3: 50, 4: 2000}, 5: {3: 20, 4: 400, 5: 8000}}
LOTTO_XL_PRIZES = {(2, False): 100, (2, True): 200, (3, False): 500, (3, True): 1000,
                   (4, False): 1500, (4, True): 2500, (5, False): 100000, (5, True): 2500000}


def result_url(product, day):
    if product == "lotto":
        return f"{LOTTO_HOME}trekkingsuitslag/{day}"
    if product == "luckyday":
        return f"https://luckyday.nederlandseloterij.nl/uitslag?date={day}"
    return f"https://miljoenenspel.nederlandseloterij.nl/trekkingsuitslag?draw-id={million_draw_id(day)}"


def million_draw_id(day):
    return day.replace("-", "") + "MJS"


def is_super_saturday(day):
    return day.weekday() == 5 and (day + timedelta(days=7)).month != day.month


def valid_numbers(numbers, minimum, maximum_count, highest):
    return (
        minimum <= len(numbers) <= maximum_count
        and all(type(number) is int and 1 <= number <= highest for number in numbers)
        and len(numbers) == len(set(numbers))
    )


def prepare_ticket(product, data, today):
    """Validate form data once, keeping a single entry for a multi-draw ticket."""
    try:
        start = date.fromisoformat(data.get("draw_date", ""))
        stop = date.fromisoformat(data["through"]) if data.get("through") else None
    except ValueError as err:
        raise ValueError("Kies een geldige trekkingsdatum.") from err
    mode = data.get("play_mode", "single")
    maximum = date(today.year + 1, 12, 31)
    minimum = max(today - timedelta(days=364), date(2025, 7, 12))
    if mode == "single":
        stop = start
    if mode == "range" and stop is None:
        raise ValueError("Kies ook de laatste trekking op je lot.")
    if not minimum <= start <= maximum or stop is not None and not start <= stop <= maximum:
        raise ValueError("Kies beschikbare trekkingsdata. De einddatum moet op of na de eerste trekking vallen.")
    if product != "luckyday" and (start.weekday() != 5 or stop is not None and stop.weekday() != 5):
        raise ValueError("Kies een trekking op zaterdag.")
    weekdays = sorted(set(data.get("weekdays", []))) if product == "luckyday" and mode == "subscription" else []
    if product == "luckyday" and mode == "subscription" and not weekdays:
        raise ValueError("Vink de weekdagen aan waarop je lot meespeelt.")
    fields = {
        "draw_date": start.isoformat(), "through": stop.isoformat() if stop else None,
        "play_mode": mode, "weekdays": weekdays,
        "result": _result(start.isoformat(), "waiting", result_url(product, start.isoformat()), label=draw_label(start.isoformat())),
    }
    if product == "miljoenenspel":
        codes = [re.sub(r"\s+", "", code).upper() for code in data.get("numbers", [])]
        if not codes or any(not MILLION_PATTERN.fullmatch(code) for code in codes):
            raise ValueError("Vul per regel een lotnummer met vijf cijfers en één letter in, bijvoorbeeld 01234 A.")
        if len(set(codes)) != len(codes):
            raise ValueError("Een Miljoenenspel-lotnummer staat dubbel in de lijst.")
        return {**fields, "number": codes[0], "numbers": codes}

    lines = []
    for line in data.get("game_lines", []):
        numbers = line["numbers"]
        if product == "lotto":
            variant = line.get("variant", "regular")
            count = {"regular": 6, "four": 4, "five": 5}[variant]
            if not valid_numbers(numbers, count, count, 45):
                raise ValueError(f"Vul per Lotto-speelrij {count} verschillende getallen van 1 t/m 45 in.")
            stake = line.get("stake", 150)
            if variant != "regular" and (not 150 <= stake <= 2250 or stake % 150):
                raise ValueError("Gebruik voor Lotto 4/5 een inleg van € 1,50 t/m € 22,50 in stappen van € 1,50.")
            lotto_draw = line.get("lotto_draw", "first")
            if lotto_draw == "second" and mode == "single" and not is_super_saturday(start):
                raise ValueError("Kies een Super Zaterdag voor alleen de tweede trekking.")
            lines.append({
                "numbers": sorted(numbers), "xl": variant == "regular" and line.get("xl", False),
                "lotto_draw": lotto_draw, "variant": variant, "stake": stake,
            })
        else:
            if not valid_numbers(numbers, 1, 10, 80):
                raise ValueError("Vul per Lucky Day-lot één tot tien verschillende getallen van 1 t/m 80 in.")
            stake = line.get("stake", 150)
            bonus = line.get("bonus", False)
            if not 150 <= stake <= 2250 or stake % 150 or bonus and stake > 450:
                raise ValueError("Gebruik een inleg van € 1,50 t/m € 22,50 per lot, maximaal € 4,50 met Bonusspel.")
            lines.append({"numbers": sorted(numbers), "stake": stake, "bonus": bonus})
    if not lines:
        raise ValueError("Voeg minstens één speelrij toe.")
    return {**fields, "number": "", "game_lines": lines}


def draw_days(ticket, now):
    """Yield due dates newest first, bounded by the public annual archive."""
    start = max(date.fromisoformat(ticket["draw_date"]), now.date() - timedelta(days=364))
    product = ticket["product"]
    hour, minute = PUBLISH_TIMES[product]
    latest = now.date() - timedelta(days=(now.hour, now.minute) < (hour, minute))
    end = min(latest, date.fromisoformat(ticket["through"])) if ticket["through"] else latest
    weekdays = ticket["weekdays"] or (range(7) if product == "luckyday" else (5,))
    second_only = product == "lotto" and all(line["lotto_draw"] == "second" for line in ticket["game_lines"])
    for offset in range((end - start).days + 1):
        day = end - timedelta(days=offset)
        if day.weekday() in weekdays and (not second_only or is_super_saturday(day)):
            yield day.isoformat()


def parse_lotto_jackpot(page, now):
    """Read the upcoming amount in cents from the official site."""
    match = _NUXT.search(page)
    if not match:
        raise SourceFormatError("De Lotto-site bevat geen jackpotgegevens.")
    try:
        nodes = json.loads(match[1])
        block_type = nodes.index("HomePageUpcomingDrawInfoFuture")
        draws = []
        for node in nodes:
            if not isinstance(node, dict) or node.get("_type") != block_type:
                continue
            draw = datetime.fromisoformat(_expand(nodes, node["drawDateTime"]))
            amount = _expand(nodes, node["jackpotAmount"])
            if draw.tzinfo is not None and draw > now and draw.weekday() == 5 and type(amount) is int and amount > 0:
                draws.append((draw, amount))
        if draws:
            draw, amount = min(draws)
            return {"amount": euro(amount).removesuffix(",00"), "date": draw.date().isoformat(),
                    "expires_at": draw.isoformat()}
        return None
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise SourceFormatError("De Lotto-jackpot kon niet worden gelezen.") from err


@dataclass(frozen=True)
class LottoDraw:
    numbers: tuple
    reserve: int
    xl: bool
    guaranteed: bool


def parse_lotto(page, day):
    """Require the complete, dated draw set in the order published by Lotto."""
    match = _NUXT.search(page)
    if not match:
        raise SourceFormatError("De Lotto-trekking ontbreekt.")
    try:
        nodes = json.loads(match[1])
        day_type = nodes.index("DrawResultItemViewModel")
        draws = []
        for node in nodes:
            if not isinstance(node, dict) or node.get("_type") != day_type:
                continue
            row = {key: _expand(nodes, value) for key, value in node.items()}
            winning = row["winningNumbers"]
            numbers, reserve = winning["numbers"], winning["bonusNumber"]
            if (row["draw"]["drawDate"] != day or not valid_numbers(numbers, 6, 6, 45)
                    or type(reserve) is not int or not 1 <= reserve <= 45 or reserve in numbers):
                raise SourceFormatError("De Lotto-trekking bevat niet de verwachte datum of getallen.")
            draws.append(LottoDraw(tuple(numbers), reserve, row["isXlDraw"], row["jackpotGuaranteed"]))
        expected = [False, True] * (2 if is_super_saturday(date.fromisoformat(day)) else 1)
        if [draw.xl for draw in draws] != expected:
            raise SourceFormatError("De Lotto-uitslag is nog niet volledig gepubliceerd.")
        return draws
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise SourceFormatError("De officiële Lotto-uitslag kon niet worden gelezen.") from err


class _LuckyResult(HTMLParser):
    data = None

    def handle_starttag(self, tag, attrs):
        if tag == "draw-result":
            self.data = dict(attrs).get(":selected-draw-result")


def parse_lucky_day(page, day):
    parser = _LuckyResult()
    parser.feed(page)
    try:
        value = json.loads(parser.data)
        numbers, factor = value["result"]["numbers"], value["result"]["bonusFactor"]
        if (value["drawId"] != day.replace("-", "") + "LDY" or value["drawStatus"] != "PUBLISHED"
                or date.fromisoformat(value["drawDateTime"][:10]).isoformat() != day
                or not valid_numbers(numbers, 20, 20, 80) or type(factor) is not int or factor not in (1, 3, 5, 10)):
            raise SourceFormatError("Lucky Day heeft deze trekking nog niet volledig gepubliceerd.")
        return frozenset(numbers), factor
    except (KeyError, AttributeError, TypeError, ValueError) as err:
        raise SourceFormatError("De Lucky Day-uitslag kon niet worden gelezen.") from err


def parse_million(payload, day):
    try:
        value = json.loads(payload)
        main = value["mainPrize"]
        number = re.sub(r"\s+", "", main["winningTicketNumber"]).upper()
        prizes = value["secondaryPrizes"]
        letters = {item["winningLetter"]: item["winnings"] for item in prizes}
        if (value["_type"] != "DrawResultsResponseViewModel" or value["draw"]["drawId"] != million_draw_id(day)
                or value["draw"]["drawDate"][:10] != day or not MILLION_PATTERN.fullmatch(number)
                or main["winnings"] not in (5000000, 100000000) or len(prizes) != 3 or len(letters) != 3
                or sorted(letters.values()) != [100, 200, 200]
                or any(not re.fullmatch(r"[A-Z]", letter) for letter in letters)):
            raise SourceFormatError("Miljoenenspel heeft deze trekking nog niet volledig gepubliceerd.")
        return number, main["winnings"], letters
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise SourceFormatError("De Miljoenenspel-uitslag kon niet worden gelezen.") from err


class _Prizes:
    def __init__(self):
        self.cents = 0
        self.free = 0
        self.unpriced = 0
        self.review = False
        self.details = []

    def result(self, product, day):
        prizes = []
        if self.cents:
            prizes.append(euro(self.cents) + (" bruto" if product != "miljoenenspel" else ""))
        if self.free:
            prizes.append("1 gratis lot" if self.free == 1 else f"{self.free} gratis loten")
        if self.unpriced:
            prizes.append("Bedrag officieel controleren")
        status = "won" if prizes else ("review" if self.review else "none")
        summary = " + ".join(prizes)
        result = _result(day, status, result_url(product, day),
                         ([summary] if summary else []) + self.details, label=draw_label(day))
        return {**result, "prize_cents": self.cents, "free_lots": self.free,
                "prize_pending": bool(self.unpriced or self.review), "prize_summary": summary}


def match_lotto(draws, ticket, day):
    prizes = _Prizes()
    for iteration, draw in enumerate(draws):
        second = iteration >= 2
        label = ("Lotto XL" if draw.xl else "Lotto") + (" · tweede trekking" if second else "")
        for index, line in enumerate(ticket["game_lines"], 1):
            if (draw.xl and not line["xl"]) or line["lotto_draw"] == ("first" if second else "second"):
                continue
            hits = len(set(line["numbers"]).intersection(draw.numbers))
            if line.get("variant", "regular") != "regular":
                count = len(line["numbers"])
                amount = line["stake"] * LOTTO_45_PRIZES[count].get(hits, 0)
                prizes.cents += amount
                detail = euro(amount) + " bruto" if amount else "Geen prijs"
                suffix = " · tweede trekking" if second else ""
                prizes.details.append(f"Lotto 4/5{suffix} · rij {index} · {hits} van {count} goed · {detail}")
                continue
            reserve = draw.reserve in line["numbers"]
            tier = (LOTTO_XL_PRIZES if draw.xl else LOTTO_PRIZES).get((hits, reserve))
            prefix = f"{label} · rij {index} · {hits} goed" + (" + reserve" if reserve else "")
            if hits == 6 or (not draw.xl and hits == 5 and reserve):
                prizes.unpriced += 1
                detail = "Hoofdprijs, controleer je officiële aandeel" if hits == 6 else "Hoge prijsklasse, controleer je officiële uitbetaling"
            elif not draw.xl and draw.guaranteed:
                prizes.review = True
                detail = "Gele bal. Controleer de officiële uitbetaling voor deze rij."
                if tier is not None:
                    prizes.unpriced += 1
            elif tier == "free":
                prizes.free += 1
                detail = "Gratis Lotto-lot"
            elif tier:
                prizes.cents += tier
                detail = euro(tier) + " bruto"
            else:
                detail = "Geen prijs"
            prizes.details.append(f"{prefix} · {detail}")
    return prizes.result("lotto", day)


def match_lucky_day(draw, ticket, day):
    winning, bonus_factor = draw
    prizes = _Prizes()
    for index, line in enumerate(ticket["game_lines"], 1):
        count = len(line["numbers"])
        hits = len(winning.intersection(line["numbers"]))
        tier = LUCKY_PRIZES[count].get(hits)
        factor = bonus_factor if line["bonus"] else 1
        detail = "Geen prijs"
        if tier == "free":
            prizes.free += factor
            detail = "Gratis lot" if factor == 1 else f"{factor} gratis loten"
        elif tier:
            amount = tier * line["stake"] * factor
            if hits == count and count in (8, 9, 10):
                prizes.unpriced += 1
                detail = f"Prijsklasse {euro(amount)} bruto volgens schema. Controleer het uitbetaalde bedrag."
            else:
                prizes.cents += amount
                detail = euro(amount) + " bruto"
        bonus_note = f" · Bonus ×{factor}" if line["bonus"] else ""
        prizes.details.append(f"Lot {index} · {hits} van {count} goed{bonus_note} · {detail}")
    return prizes.result("luckyday", day)


def match_million(draw, ticket, day):
    winner, amount, letters = draw
    prizes = _Prizes()
    for number in ticket["numbers"]:
        value = amount if number == winner else letters.get(number[-1], 0)
        prizes.cents += value
        kind = ("Hoofdprijs" if amount == 100000000 else "Weekprijs") if number == winner else "Letterprijs"
        detail = f"{kind} {euro(value)}" if value else "Geen prijs"
        prizes.details.append(f"{number[:5]} {number[-1]} · {detail}")
    return prizes.result("miljoenenspel", day)
